"""Fail-closed, offline validation of HillStreet's staged Omdia agentic blueprint.

The validator never calls network APIs, writes data, uses secrets or deploys.
"""
import json
from pathlib import Path

PROJECTS = frozenset({
    "hillstreet", "open-box", "open-connect", "open-system", "open-claw",
    "open-teleset", "open-tgate", "open-automation"
})
AGENTS = frozenset({"codex", "opencode", "openclaw", "hermes", "qoder", "teamily"})
WEIGHTS = {"D1": 30, "D2": 25, "D3": 25, "D4": 10, "D5": 10}

def validate(data, *, canonical_projects=None):
    if not isinstance(data, dict):
        return ["Blueprint must be a JSON object"]
    errors = []
    if data.get("schema") != "hillstreet.agentic-implementation-blueprint/v1":
        errors.append("Schema mismatch")
    if data.get("parent") != "master-hillstreet" or data.get("target_tencent_region") != "ap-hongkong":
        errors.append("Parent or target region mismatch")
    if data.get("deployment_mode") != "staged-not-production-autonomous":
        errors.append("Must remain staged")
    report = data.get("evidence", {}).get("report", {}) if isinstance(data.get("evidence"), dict) else {}
    if report.get("publisher") != "Omdia" or report.get("published") != "2026-05":
        errors.append("Omdia source provenance missing")
    dims = data.get("omdia_dimensions")
    if not isinstance(dims, list):
        return errors + ["Dimensions must be a list"]
    ids = [x.get("id") for x in dims if isinstance(x, dict)]
    if len(dims) != 5 or set(ids) != set(WEIGHTS) or len(ids) != 5:
        errors.append("Five distinct Omdia dimensions required")
    else:
        for dim in dims:
            if dim.get("weight_percent") != WEIGHTS[dim["id"]]:
                errors.append("Incorrect Omdia dimension weight: " + dim["id"])
            if dim.get("baseline") != "not-measured":
                errors.append("Unverified baseline claimed")
            if not isinstance(dim.get("evidence_metrics"), list) or not dim["evidence_metrics"]:
                errors.append("Evidence metrics missing for " + dim["id"])
        if sum(dim.get("weight_percent", 0) for dim in dims) != 100:
            errors.append("Weights must total 100")
    projects = data.get("project_inventory")
    if not isinstance(projects, list) or len(projects) != 8 or set(projects) != PROJECTS:
        errors.append("Eight unique approved projects required")
    if canonical_projects is not None and set(projects or ()) != set(canonical_projects):
        errors.append("Project inventory differs from canonical manifest")
    agentdata = data.get("agents")
    if not isinstance(agentdata, dict):
        return errors + ["Agent definitions absent"]
    clients = agentdata.get("clients")
    if not isinstance(clients, list) or len(clients) != 6 or set(clients) != AGENTS:
        errors.append("Six unique known agent clients required")
    controls = agentdata.get("controls", {})
    if not isinstance(controls, dict) or any(v is not False for v in controls.values()):
        errors.append("Cross-project and production agent controls must be disabled")
    flow = data.get("workflow", {})
    if not isinstance(flow, dict) or flow.get("production_release_requires_approval") is not True:
        errors.append("Human-approved production release required")
    else:
        models = flow.get("free_model_first", {})
        if not isinstance(models, dict) or models.get("paid_fallback_enabled") is not False or models.get("budget_usd_without_approval") != 0:
            errors.append("Free-first budget policy violated")
        if flow.get("automated_through") != "security_review":
            errors.append("Autonomy exceeds review-only boundary")
    gates = data.get("readiness_gates")
    if not isinstance(gates, dict) or not gates or any(value is not False for value in gates.values()):
        errors.append("Unverified go-live gates cannot be marked passing")
    prohibited = set(data.get("prohibited_now", [])) if isinstance(data.get("prohibited_now"), list) else set()
    for op in ("create_billable_resources", "move_private_data", "delete_source_databases", "merge_unreviewed_pr", "auto_deploy_production"):
        if op not in prohibited:
            errors.append("Required prohibited operation missing: " + op)
    milestones = data.get("milestones")
    if not isinstance(milestones, list) or [m.get("id") for m in milestones if isinstance(m, dict)] != ["P0", "P1", "P2", "P3", "P4"] or any(m.get("state") != "blocked" for m in milestones if isinstance(m, dict)):
        errors.append("Milestones must remain blocked pending live verification")
    return errors

def main():
    here = Path(__file__).resolve().parent
    blueprint = json.loads((here / "implementation-blueprint.json").read_text(encoding="utf-8"))
    project_doc = json.loads((here.parent / "config" / "projects.json").read_text(encoding="utf-8"))
    projects = [p["slug"] for p in project_doc["projects"]]
    errors = validate(blueprint, canonical_projects=projects)
    if errors:
        print("FAIL: " + "; ".join(errors))
        return 1
    print("PASS: five Omdia factors, eight projects, six agents and blocked production gates")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
