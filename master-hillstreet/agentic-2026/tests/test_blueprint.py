"""Offline synthetic tests for the Master HillStreet Omdia rollout gates."""
import copy
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from validate_blueprint import validate

DATA = json.loads((ROOT / "implementation-blueprint.json").read_text(encoding="utf-8"))
PROJECTS = [x["slug"] for x in json.loads((ROOT.parent / "config" / "projects.json").read_text(encoding="utf-8"))["projects"]]

class BlueprintValidationTests(unittest.TestCase):
    def check_rejected(self, change):
        obj = copy.deepcopy(DATA)
        change(obj)
        self.assertTrue(validate(obj, canonical_projects=PROJECTS))

    def test_reference_baseline_passes(self):
        self.assertEqual(validate(DATA, canonical_projects=PROJECTS), [])

    def test_source_publisher_required(self):
        self.check_rejected(lambda d: d["evidence"]["report"].update(publisher="Other"))

    def test_source_date_required(self):
        self.check_rejected(lambda d: d["evidence"]["report"].update(published="2025-01"))

    def test_cannot_invent_score(self):
        self.check_rejected(lambda d: d["omdia_dimensions"][0].update(baseline=5))

    def test_weight_drift(self):
        self.check_rejected(lambda d: d["omdia_dimensions"][0].update(weight_percent=25))

    def test_duplicate_dimension(self):
        self.check_rejected(lambda d: d["omdia_dimensions"][1].update(id="D1"))

    def test_cannot_remove_measurements(self):
        self.check_rejected(lambda d: d["omdia_dimensions"][2].update(evidence_metrics=[]))

    def test_region_must_be_hong_kong(self):
        self.check_rejected(lambda d: d.update(target_tencent_region="ap-singapore"))

    def test_parent_is_single(self):
        self.check_rejected(lambda d: d.update(parent="other-parent"))

    def test_no_duplicate_project(self):
        self.check_rejected(lambda d: d["project_inventory"].__setitem__(7, "open-box"))

    def test_no_extra_agent(self):
        self.check_rejected(lambda d: d["agents"]["clients"].append("unreviewed-root-agent"))

    def test_no_cross_project_secrets(self):
        self.check_rejected(lambda d: d["agents"]["controls"].update(cross_project_secret_sharing=True))

    def test_no_unreviewed_merge(self):
        self.check_rejected(lambda d: d["agents"]["controls"].update(auto_merge_production=True))

    def test_no_auto_production_release(self):
        self.check_rejected(lambda d: d["workflow"].update(production_release_requires_approval=False))

    def test_no_paid_fallback(self):
        self.check_rejected(lambda d: d["workflow"]["free_model_first"].update(paid_fallback_enabled=True))

    def test_no_unapproved_budget(self):
        self.check_rejected(lambda d: d["workflow"]["free_model_first"].update(budget_usd_without_approval=10))

    def test_cannot_fake_ci_readiness(self):
        self.check_rejected(lambda d: d["readiness_gates"].update(github_actions_smoke_passing=True))

    def test_cannot_fake_hong_kong_database(self):
        self.check_rejected(lambda d: d["readiness_gates"].update(tencentdb_hk_destination_verified=True))

    def test_cannot_claim_complete_milestone(self):
        self.check_rejected(lambda d: d["milestones"][0].update(state="complete"))

    def test_deletion_must_be_prohibited(self):
        self.check_rejected(lambda d: d["prohibited_now"].remove("delete_source_databases"))

    def test_cannot_enable_excess_autonomy(self):
        self.check_rejected(lambda d: d["workflow"].update(automated_through="production_deploy"))

    def test_no_missing_canonical_project(self):
        fake = [x for x in PROJECTS if x != "open-box"]
        self.assertTrue(validate(DATA, canonical_projects=fake))

    def test_invalid_input_rejected(self):
        self.assertTrue(validate(None))

if __name__ == "__main__":
    unittest.main()
