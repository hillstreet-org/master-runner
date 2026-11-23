"""Offline tests of the staged no-data-loss migration contract."""
import copy
import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from validate_plan import validate
PLAN = json.loads((ROOT / "plan.json").read_text())

class PlanTests(unittest.TestCase):
    def test_original_is_safe(self):
        self.assertEqual(validate(PLAN), [])

    def test_reject_new_paid_compute(self):
        p = copy.deepcopy(PLAN); p["deployment"]["new_tencent_server"] = True
        self.assertTrue(validate(p))

    def test_reject_auto_cutover(self):
        p = copy.deepcopy(PLAN); p["gates"]["allow_automatic_cutover"] = True
        self.assertTrue(validate(p))

    def test_reject_storage_deletion(self):
        p = copy.deepcopy(PLAN); p["gates"]["allow_storage_object_deletion"] = True
        self.assertTrue(validate(p))

    def test_reject_source_deletion(self):
        p = copy.deepcopy(PLAN); p["gates"]["allow_source_deletion"] = True
        self.assertTrue(validate(p))

    def test_reject_unapproved_egress(self):
        p = copy.deepcopy(PLAN); p["gates"]["allow_unapproved_egress"] = True
        self.assertTrue(validate(p))

    def test_reject_fake_tencent_db(self):
        p = copy.deepcopy(PLAN); p["deployment"]["tencent_database_destination"]["instance_id"] = "fake"
        self.assertTrue(validate(p))

    def test_reject_fake_tencent_bucket(self):
        p = copy.deepcopy(PLAN); p["deployment"]["tencent_object_destination"]["bucket"] = "fake"
        self.assertTrue(validate(p))

    def test_reject_fake_verified_backup(self):
        p = copy.deepcopy(PLAN); p["gates"]["source_backup_verified"] = True
        self.assertTrue(validate(p))

    def test_reject_wrong_region(self):
        p = copy.deepcopy(PLAN); p["region"] = "ap-singapore"
        self.assertTrue(validate(p))

    def test_reject_duplicate_project(self):
        p = copy.deepcopy(PLAN); p["known_existing"][7]["logical_project"] = "open-box"
        self.assertTrue(validate(p))

    def test_reject_project_cutover(self):
        p = copy.deepcopy(PLAN); p["known_existing"][0]["target_status"] = "cut-over"
        self.assertTrue(validate(p))

    def test_reject_public_database(self):
        p = copy.deepcopy(PLAN); p["security"]["expose_db_to_open_internet"] = True
        self.assertTrue(validate(p))

    def test_reject_credential_reuse(self):
        p = copy.deepcopy(PLAN); p["security"]["reuse_user_pasted_keys"] = True
        self.assertTrue(validate(p))

    def test_reject_provider_swap(self):
        p = copy.deepcopy(PLAN); p["deployment"]["compute_provider"] = "tencent-cvm"
        self.assertTrue(validate(p))

if __name__ == "__main__":
    unittest.main()
