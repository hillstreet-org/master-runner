import importlib.util
import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = Path(__file__).resolve().parents[1] / "templates/python/sentry_agent_monitoring.py"
spec = importlib.util.spec_from_file_location("sentry_agent_monitoring", MODULE_PATH)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class SentryAgentMonitoringTests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        fake = types.SimpleNamespace(
            init=lambda **kw: self.calls.append(("init", kw)),
            set_user=lambda data: self.calls.append(("set_user", data)),
            set_tag=lambda key, value: self.calls.append(("set_tag", key, value)),
        )
        self.fake_sdk = patch.dict(sys.modules, {"sentry_sdk": fake})
        self.fake_sdk.start()
        self.addCleanup(self.fake_sdk.stop)

    def test_no_dsn_disables_sdk(self):
        with patch.dict(os.environ, {"SENTRY_DSN": ""}, clear=True):
            self.assertFalse(module.configure_sentry())
            self.assertEqual(self.calls, [])

    def test_private_defaults(self):
        with patch.dict(os.environ, {"SENTRY_DSN": "https://public@example.invalid/123"}, clear=True):
            self.assertTrue(module.configure_sentry())
        args = self.calls[0][1]
        self.assertEqual(args["traces_sample_rate"], 0.1)
        self.assertEqual(args["data_collection"]["gen_ai"], {"inputs": False, "outputs": False})

    def test_invalid_sample_rate_fails_closed(self):
        with patch.dict(os.environ, {"SENTRY_DSN": "test", "SENTRY_TRACES_SAMPLE_RATE": "2"}, clear=True):
            with self.assertRaises(ValueError):
                module.configure_sentry()
        self.assertEqual(self.calls, [])

    def test_session_uses_opaque_id(self):
        module.annotate_session(conversation_id="session-42", user_id="opaque-13")
        self.assertEqual(self.calls[-2:], [
            ("set_user", {"id": "opaque-13"}),
            ("set_tag", "gen_ai.conversation.id", "session-42"),
        ])


if __name__ == "__main__":
    unittest.main()
