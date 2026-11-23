"""Durable replay protection regression tests, entirely offline and synthetic."""
import hashlib
import hmac
import json
import pathlib
import stat
import sys
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from durable_registry import SQLiteDeliveryRegistry
from event_intake import classify_event

SECRET = b"not-a-real-production-secret"
PROJECTS = {"hillstreet-ph/open-box": "open-box"}

def signed_event(delivery="synthetic-delivery-001"):
    event = {"repository": {"full_name": "hillstreet-ph/open-box"},
             "ref": "refs/heads/main", "after": "a" * 40, "deleted": False}
    body = json.dumps(event).encode("utf-8")
    headers = {
        "X-Hub-Signature-256": "sha256=" + hmac.new(SECRET, body, hashlib.sha256).hexdigest(),
        "X-GitHub-Event": "push",
        "X-GitHub-Delivery": delivery,
    }
    return body, headers

class DurableRegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="hillstreet-event-dedup-")
        self.addCleanup(self.tmp.cleanup)
        self.db = pathlib.Path(self.tmp.name) / "deliveries.sqlite3"

    def registry(self, clock=lambda: 1000):
        return SQLiteDeliveryRegistry(self.db, retention_seconds=3600, clock=clock)

    def test_first_delivery_accepted_once(self):
        r = self.registry()
        self.assertFalse(r.is_duplicate_or_mark("synthetic-delivery-001"))
        self.assertTrue(r.is_duplicate_or_mark("synthetic-delivery-001"))

    def test_duplicate_survives_registry_recreation(self):
        self.assertFalse(self.registry().is_duplicate_or_mark("synthetic-delivery-001"))
        self.assertTrue(self.registry().is_duplicate_or_mark("synthetic-delivery-001"))

    def test_two_different_deliveries_accepted(self):
        r = self.registry()
        self.assertFalse(r.is_duplicate_or_mark("synthetic-delivery-001"))
        self.assertFalse(r.is_duplicate_or_mark("synthetic-delivery-002"))

    def test_ttl_reuse_only_after_expiry(self):
        self.assertFalse(self.registry(clock=lambda: 1000).is_duplicate_or_mark("synthetic-delivery-001"))
        self.assertTrue(self.registry(clock=lambda: 4599).is_duplicate_or_mark("synthetic-delivery-001"))
        self.assertFalse(self.registry(clock=lambda: 4600).is_duplicate_or_mark("synthetic-delivery-001"))

    def test_deliveries_are_not_stored_as_plaintext(self):
        self.registry().is_duplicate_or_mark("synthetic-delivery-001")
        data = self.db.read_bytes()
        self.assertNotIn(b"synthetic-delivery-001", data)
        self.assertIn(hashlib.sha256(b"synthetic-delivery-001").hexdigest().encode(), data)

    def test_permissions_are_owner_only(self):
        self.registry()
        self.assertEqual(stat.S_IMODE(self.db.stat().st_mode), 0o600)

    def test_concurrent_duplicate_acceptance_is_atomic(self):
        with ThreadPoolExecutor(max_workers=8) as pool:
            outcomes = list(pool.map(
                lambda _: self.registry().is_duplicate_or_mark("synthetic-delivery-001"),
                range(20),
            ))
        self.assertEqual(outcomes.count(False), 1)
        self.assertEqual(outcomes.count(True), 19)

    def test_same_registry_used_by_signed_event_intake(self):
        body, headers = signed_event()
        first = classify_event(body, headers, webhook_secret=SECRET,
                               allowed_repositories=PROJECTS, registry=self.registry())
        second = classify_event(body, headers, webhook_secret=SECRET,
                                allowed_repositories=PROJECTS, registry=self.registry())
        self.assertEqual(first["status"], "accepted_read_only")
        self.assertEqual(second["status"], "duplicate")
        self.assertFalse(first["executed"])

    def test_missing_parent_path_fails_closed(self):
        target = pathlib.Path(self.tmp.name) / "not-existing" / "replay.db"
        with self.assertRaises((FileNotFoundError, ValueError)):
            SQLiteDeliveryRegistry(target)

    def test_too_short_retention_rejected(self):
        with self.assertRaises(ValueError):
            SQLiteDeliveryRegistry(self.db, retention_seconds=0)

    def test_invalid_delivery_id_rejected(self):
        r = self.registry()
        with self.assertRaises(ValueError):
            r.is_duplicate_or_mark("../unsafe")

    def test_invalid_clock_fails_closed(self):
        with self.assertRaises(ValueError):
            self.registry(clock=lambda: -1).is_duplicate_or_mark("synthetic-delivery-001")

    def test_symlink_database_path_rejected(self):
        victim = pathlib.Path(self.tmp.name) / "target.txt"
        victim.write_text("keep")
        self.db.symlink_to(victim)
        with self.assertRaises(ValueError):
            self.registry()
        self.assertEqual(victim.read_text(), "keep")

if __name__ == "__main__":
    unittest.main()
