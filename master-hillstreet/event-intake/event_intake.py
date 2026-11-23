"""Signed, fail-closed GitHub event intake classification (no scheduling or code execution).

This offline library deliberately does not expose a server, run scripts, call cloud
APIs, persist credentials, or dispatch jobs. Embed only after deployment review.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
from typing import Mapping

_SHA_RE = re.compile(r"^[a-fA-F0-9]{40}$")
_DELIVERY_RE = re.compile(r"^[A-Za-z0-9_-]{8,128}$")
_PROJECT_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_MAX_BYTES = 64 * 1024
_ACCEPTED_PR_ACTIONS = frozenset({"opened", "reopened", "synchronize", "ready_for_review"})

class InMemoryDeliveryRegistry:
    """Synthetic/test registry only: a production adapter needs durable TTL and atomic writes."""
    def __init__(self):
        self._seen = set()

    def is_duplicate_or_mark(self, delivery_id: str) -> bool:
        if delivery_id in self._seen:
            return True
        self._seen.add(delivery_id)
        return False

def _reject(reason: str) -> dict:
    # Give only a fixed, low-detail reason without reflecting raw untrusted input.
    return {"status": "rejected", "reason": reason, "executed": False}

def classify_event(body: bytes, headers: Mapping[str, str], *,
                   webhook_secret: bytes, allowed_repositories: Mapping[str, str],
                   registry: InMemoryDeliveryRegistry) -> dict:
    """Classify one signed push/PR event into safe project metadata.

    No network operations; no action beyond updating the supplied in-memory
    duplicate registry. The return value is not authorization to run PR code.
    """
    if not isinstance(body, bytes) or len(body) < 2 or len(body) > _MAX_BYTES:
        return _reject("invalid_payload")
    if not isinstance(headers, Mapping) or not isinstance(webhook_secret, bytes) or not webhook_secret:
        return _reject("authentication_missing")
    if not isinstance(allowed_repositories, Mapping) or not isinstance(registry, InMemoryDeliveryRegistry):
        return _reject("invalid_policy")
    lower = {}
    for key, value in headers.items():
        if not isinstance(key, str) or not isinstance(value, str):
            return _reject("invalid_header")
        low = key.lower()
        if low in lower:
            return _reject("ambiguous_header")
        lower[low] = value
    signature = lower.get("x-hub-signature-256")
    if not isinstance(signature, str) or not re.fullmatch(r"sha256=[a-fA-F0-9]{64}", signature):
        return _reject("bad_signature")
    expected = hmac.new(webhook_secret, body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature[7:].lower(), expected):
        return _reject("bad_signature")
    delivery_id = lower.get("x-github-delivery")
    if not isinstance(delivery_id, str) or not _DELIVERY_RE.fullmatch(delivery_id):
        return _reject("invalid_delivery")
    event_type = lower.get("x-github-event")
    if event_type not in ("push", "pull_request"):
        return _reject("unsupported_event")
    try:
        payload = json.loads(body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return _reject("invalid_json")
    if not isinstance(payload, dict):
        return _reject("invalid_json")
    repo = payload.get("repository")
    repo_name = repo.get("full_name") if isinstance(repo, dict) else None
    project = allowed_repositories.get(repo_name) if isinstance(repo_name, str) else None
    if not isinstance(project, str) or not _PROJECT_RE.fullmatch(project):
        return _reject("repository_not_allowed")
    if event_type == "push":
        if payload.get("ref") != "refs/heads/main" or payload.get("deleted") is not False:
            return _reject("unapproved_branch")
        revision = payload.get("after")
    else:
        if payload.get("action") not in _ACCEPTED_PR_ACTIONS:
            return _reject("unapproved_pr_action")
        pull = payload.get("pull_request")
        number = pull.get("number") if isinstance(pull, dict) else None
        head = pull.get("head") if isinstance(pull, dict) else None
        revision = head.get("sha") if isinstance(head, dict) else None
        if not isinstance(number, int) or isinstance(number, bool) or not (1 <= number <= 2**31):
            return _reject("invalid_pr")
    if not isinstance(revision, str) or not _SHA_RE.fullmatch(revision):
        return _reject("invalid_revision")
    if registry.is_duplicate_or_mark(delivery_id):
        return {"status": "duplicate", "executed": False}
    return {
        "status": "accepted_read_only",
        "project": project,
        "event": event_type,
        "revision": revision.lower(),
        "delivery_id": delivery_id,
        "executed": False,
    }
