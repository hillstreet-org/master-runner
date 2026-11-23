"""Durable, atomic delivery-ID deduplication for the offline GitHub event intake.

This is a building block, NOT a deployed webhook listener. It stores only
SHA-256 digests of GitHub delivery IDs with expiration timestamps. Deploy only
on a verified persistent, encrypted private volume with appropriate backups.
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import sqlite3
import stat
import time
from typing import Callable

from event_intake import InMemoryDeliveryRegistry

_ID_RE = re.compile(r"^[A-Za-z0-9_-]{8,128}$")


class SQLiteDeliveryRegistry(InMemoryDeliveryRegistry):
    """Atomic durable deduplication across calls, threads and process restarts.

    If storage fails, raises rather than accepting an event as new.
    Never use this registry against an ephemeral Railway container filesystem.
    """

    def __init__(
        self, path: str | os.PathLike[str], *,
        retention_seconds: int = 86400,
        clock: Callable[[], int | float] = time.time,
    ):
        if isinstance(retention_seconds, bool) or not isinstance(retention_seconds, int) or not (1 <= retention_seconds <= 2592000):
            raise ValueError("Retention must be between 1 second and 30 days")
        if not callable(clock):
            raise ValueError("Clock must be callable")
        self.path = Path(path)
        self.retention_seconds = retention_seconds
        self.clock = clock
        if self.path.is_symlink():
            raise ValueError("Symlink database path is forbidden")
        if not self.path.parent.is_dir():
            raise FileNotFoundError("A trusted directory must already exist")
        if not self.path.parent.resolve().is_dir():
            raise ValueError("Invalid storage parent")
        if self.path.exists() and not self.path.is_file():
            raise ValueError("Database location must be a regular file")

        # Atomic, concurrent-safe open. Never follow a replaced symlink.
        flags = os.O_CREAT | os.O_RDWR | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(str(self.path), flags, 0o600)
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError("Database must be a regular file")
            os.fchmod(fd, 0o600)
        finally:
            os.close(fd)
        with self._connect() as db:
            db.execute("CREATE TABLE IF NOT EXISTS deliveries ("
                       "delivery_digest TEXT PRIMARY KEY, expires_at INTEGER NOT NULL)")
            db.execute("CREATE INDEX IF NOT EXISTS deliveries_expiry ON deliveries(expires_at)")

    def _connect(self):
        db = sqlite3.connect(str(self.path), timeout=10, isolation_level=None)
        db.execute("PRAGMA busy_timeout=10000")
        db.execute("PRAGMA synchronous=FULL")
        db.execute("PRAGMA secure_delete=ON")
        return db

    def is_duplicate_or_mark(self, delivery_id: str) -> bool:
        if not isinstance(delivery_id, str) or not _ID_RE.fullmatch(delivery_id):
            raise ValueError("Invalid delivery id")
        now = self.clock()
        if isinstance(now, bool) or not isinstance(now, (int, float)) or now < 0 or now > 10**12:
            raise ValueError("Invalid time")
        now = int(now)
        digest = hashlib.sha256(delivery_id.encode("ascii")).hexdigest()
        expiry = now + self.retention_seconds
        with self._connect() as db:
            # SQLite serializes writers across separate processes and connections.
            db.execute("BEGIN IMMEDIATE")
            try:
                cursor = db.execute(
                    "INSERT INTO deliveries (delivery_digest, expires_at) VALUES (?, ?) "
                    "ON CONFLICT(delivery_digest) DO UPDATE SET expires_at=excluded.expires_at "
                    "WHERE deliveries.expires_at <= ?",
                    (digest, expiry, now),
                )
                duplicate = cursor.rowcount == 0
                db.commit()
                return duplicate
            except BaseException:
                db.rollback()
                raise

    def remove_expired(self) -> int:
        """Explicit maintenance only; never called implicitly by the webhook."""
        now = int(self.clock())
        if now < 0:
            raise ValueError("Invalid time")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            try:
                cursor = db.execute("DELETE FROM deliveries WHERE expires_at <= ?", (now,))
                removed = cursor.rowcount
                db.commit()
                return removed
            except BaseException:
                db.rollback()
                raise
