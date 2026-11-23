"""Synthetic tests for GitHub signed event intake: no live network or CI dispatch."""
import hashlib
import hmac
import json
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from event_intake import classify_event, InMemoryDeliveryRegistry

SECRET = b"synthetic-test-secret-not-for-production"
ALLOWED = {"hillstreet-ph/open-box": "open-box", "hillstreet-ph/open-connect": "open-connect"}

def make(event, *, event_type="push", delivery_id="synthetic-delivery-001"):
    body = json.dumps(event, separators=(",", ":")).encode()
    sig = "sha256=" + hmac.new(SECRET, body, hashlib.sha256).hexdigest()
    return {
        "body": body,
        "headers": {"X-Hub-Signature-256": sig, "X-GitHub-Event": event_type,
                    "X-GitHub-Delivery": delivery_id}
    }

def push(repo="hillstreet-ph/open-box", ref="refs/heads/main"):
    return {"repository": {"full_name": repo}, "ref": ref, "after": "a" * 40,
            "deleted": False}

class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.store = InMemoryDeliveryRegistry()

    def dispatch(self, req, *, secret=SECRET, allow=ALLOWED, store=None):
        return classify_event(req["body"], req["headers"], webhook_secret=secret,
                              allowed_repositories=allow, registry=store or self.store)

    def test_verified_push(self):
        result = self.dispatch(make(push()))
        self.assertEqual(result["status"], "accepted_read_only")
        self.assertEqual(result["project"], "open-box")
        self.assertEqual(result["revision"], "a" * 40)
        self.assertFalse(result["executed"])

    def test_verified_pr(self):
        req = make({"repository": {"full_name": "hillstreet-ph/open-connect"},
                    "action": "opened",
                    "pull_request": {"number": 42, "head": {"sha": "b" * 40}}},
                   event_type="pull_request")
        result = self.dispatch(req)
        self.assertEqual(result["status"], "accepted_read_only")
        self.assertEqual(result["project"], "open-connect")

    def test_bad_signature(self):
        req = make(push())
        req["headers"]["X-Hub-Signature-256"] = "sha256=" + "0" * 64
        self.assertEqual(self.dispatch(req)["status"], "rejected")

    def test_missing_signature(self):
        req = make(push()); del req["headers"]["X-Hub-Signature-256"]
        self.assertEqual(self.dispatch(req)["status"], "rejected")

    def test_invalid_secret(self):
        req = make(push())
        self.assertEqual(self.dispatch(req, secret=b"")["status"], "rejected")

    def test_unapproved_repo(self):
        self.assertEqual(self.dispatch(make(push("other/private")))["status"], "rejected")

    def test_branch_restriction(self):
        self.assertEqual(self.dispatch(make(push(ref="refs/heads/untrusted")))["status"], "rejected")

    def test_deleted_branch(self):
        payload = push(); payload["deleted"] = True
        self.assertEqual(self.dispatch(make(payload))["status"], "rejected")

    def test_unknown_event_type(self):
        self.assertEqual(self.dispatch(make(push(), event_type="issue_comment"))["status"], "rejected")

    def test_duplicate_delivery(self):
        req = make(push())
        self.assertEqual(self.dispatch(req)["status"], "accepted_read_only")
        self.assertEqual(self.dispatch(req)["status"], "duplicate")

    def test_large_payload_rejected(self):
        req = make({**push(), "description": "a" * 80000})
        self.assertEqual(self.dispatch(req)["status"], "rejected")

    def test_malformed_json(self):
        req = make(push())
        req["body"] = b"{bad"
        req["headers"]["X-Hub-Signature-256"] = "sha256=" + hmac.new(SECRET, req["body"], hashlib.sha256).hexdigest()
        self.assertEqual(self.dispatch(req)["status"], "rejected")

    def test_missing_delivery_id(self):
        req = make(push()); del req["headers"]["X-GitHub-Delivery"]
        self.assertEqual(self.dispatch(req)["status"], "rejected")

    def test_wrong_pr_action(self):
        req = make({"repository": {"full_name": "hillstreet-ph/open-box"},
                    "action": "closed", "pull_request": {"number": 3, "head": {"sha": "b" * 40}}},
                   event_type="pull_request")
        self.assertEqual(self.dispatch(req)["status"], "rejected")

    def test_missing_revision(self):
        payload = push(); payload.pop("after")
        self.assertEqual(self.dispatch(make(payload))["status"], "rejected")

    def test_non_dict_headers(self):
        self.assertEqual(classify_event(b"{}", None, webhook_secret=SECRET,
                         allowed_repositories=ALLOWED, registry=self.store)["status"], "rejected")

    def test_short_commit_rejected(self):
        payload = push(); payload["after"] = "abc"
        self.assertEqual(self.dispatch(make(payload))["status"], "rejected")

    def test_no_raw_event_data_output(self):
        result = self.dispatch(make(push()))
        self.assertNotIn("payload", result)
        self.assertNotIn("headers", result)
        self.assertNotIn("signature", result)

    def test_allowlist_not_accept_non_str(self):
        req = make(push())
        self.assertEqual(self.dispatch(req, allow={"hillstreet-ph/open-box": 1})["status"], "rejected")

    def test_registry_requires_distinct_id(self):
        req = make(push())
        self.assertEqual(self.dispatch(req)["status"], "accepted_read_only")
        second = make(push("hillstreet-ph/open-connect"), delivery_id="synthetic-delivery-001")
        self.assertEqual(self.dispatch(second)["status"], "duplicate")

if __name__ == "__main__":
    unittest.main()
