"""Fail-closed validation for the *staged* Railway/Tencent Hong Kong data plan.

This module has no network, shell, credential, or cloud mutation capabilities.
"""
import json
from pathlib import Path

EXPECTED_PROJECTS = frozenset({
    "hillstreet", "open-box", "open-connect", "open-system", "open-claw",
    "open-teleset", "open-tgate", "open-automation"
})

def validate(plan):
    errors = []
    if not isinstance(plan, dict):
        return ["Manifest must be a JSON object"]
    required = ("schema", "parent", "region", "mode", "deployment", "known_existing",
                "security", "evidence", "gates")
    if not all(k in plan for k in required):
        return ["Required sections missing"]
    if plan["schema"] != "hillstreet.railway-tencent-data-migration/v1":
        errors.append("Schema mismatch")
    if plan["parent"] != "master-hillstreet" or plan["region"] != "ap-hongkong":
        errors.append("Parent or region mismatch")
    if plan["mode"] != "read-only-target-design":
        errors.append("Not a read-only target design")
    d = plan["deployment"]
    if not isinstance(d, dict):
        return errors + ["Deployment must be an object"]
    if d.get("compute_provider") != "railway" or d.get("database_provider") != "tencentdb-postgresql" or d.get("object_provider") != "tencent-cos":
        errors.append("Target provider mismatch")
    if d.get("compute_retain_existing") is not True or d.get("new_railway_service") is not False or d.get("new_tencent_server") is not False:
        errors.append("Existing compute must be retained")
    for service in ("tencent_database_destination", "tencent_object_destination"):
        v = d.get(service)
        if not isinstance(v, dict) or v.get("status") != "unverified" or v.get("region") != "ap-hongkong":
            errors.append("Destination must remain unverified and Hong Kong scoped: " + service)
    db = d.get("tencent_database_destination", {})
    obj = d.get("tencent_object_destination", {})
    if any(db.get(k) is not None for k in ("instance_id", "endpoint", "credentials_secret_ref")) or any(obj.get(k) is not None for k in ("bucket", "endpoint", "credentials_secret_ref")):
        errors.append("Do not invent or pre-authorize destinations")
    services = plan["known_existing"]
    if not isinstance(services, list) or any(not isinstance(x, dict) for x in services):
        return errors + ["Project list invalid"]
    slugs = [x.get("logical_project") for x in services]
    if len(slugs) != 8 or set(slugs) != EXPECTED_PROJECTS:
        errors.append("Project inventory must include exactly eight unique governed projects")
    if any(x.get("target_status") != "not-cut-over" for x in services):
        errors.append("Project cutover is not approved")
    sec = plan["security"]
    if not isinstance(sec, dict) or sec.get("reuse_user_pasted_keys") is not False or sec.get("expose_db_to_open_internet") is not False or sec.get("require_tls") is not True:
        errors.append("Credential or network security gate missing")
    gates = plan["gates"]
    if not isinstance(gates, dict):
        return errors + ["Gates invalid"]
    if any(value is not False for key, value in gates.items() if key.startswith("allow_")):
        errors.append("Permission-changing gates must be disabled")
    if any(value is not False for key, value in gates.items() if key.endswith("_verified") or key.endswith("_passed")):
        errors.append("No migration verification is claimed")
    return errors

def main():
    p = Path(__file__).with_name("plan.json")
    plan = json.loads(p.read_text(encoding="utf-8"))
    failures = validate(plan)
    if failures:
        print("FAIL: " + "; ".join(failures))
        return 1
    print("PASS: Hong Kong Railway/Tencent data plan is staged, no cutover authorized")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
