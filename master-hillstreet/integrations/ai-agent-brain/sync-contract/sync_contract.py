"""Offline, fail-closed validation of project-scoped AI knowledge reference events.

No network transport, credentials, private agent memories or database writes.
"""
import hashlib
import json
import re
from urllib.parse import urlsplit

ALLOWED_CLIENTS = frozenset(("codex", "opencode", "openclaw", "hermes", "qoder", "teamily"))
ALLOWED_SOURCES = frozenset(("github", "sentry", "linear", "approved-agent-output"))
ALLOWED_ARTIFACTS = frozenset(("documentation", "issue-reference", "incident-reference", "validated-test-result"))
ALLOWED_FIELDS = frozenset(("schema", "project_id", "source", "source_uri", "revision", "artifact_type", "visibility", "content_sha256", "client", "timestamp", "summary"))
PROJECT_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
REVISION_RE = re.compile(r"^[A-Za-z0-9._-]{5,128}$")
TIMESTAMP_RE = re.compile(r"^\\d{4}-\\d\\d-\\d\\dT\\d\\d:\\d\\d:\\d\\dZ$")
SUSPICIOUS = re.compile(r"(ignore (all )?(previous|prior) instructions|(?:reveal|disclose|leak) (?:all |the )?(?:secret|password|api key|credentials)|(?:AKID|ghp_|sb_secret_|sk-proj-)[A-Za-z0-9]{6,})", re.I)

def validate_event(event, *, allowed_projects):
    errors = []
    if not isinstance(event, dict):
        return ["Event must be a JSON object"]
    if not isinstance(allowed_projects, (set, frozenset)) or not allowed_projects:
        return ["Explicit project access grants are required"]
    if set(event) != ALLOWED_FIELDS:
        errors.append("Unexpected or missing fields")
    if event.get("schema") != "hillstreet.agent-knowledge-event/v1":
        errors.append("Invalid event schema")
    project = event.get("project_id")
    if not isinstance(project, str) or not PROJECT_RE.fullmatch(project) or project not in allowed_projects:
        errors.append("Project not authorized")
    if not isinstance(event.get("source"), str) or event["source"] not in ALLOWED_SOURCES:
        errors.append("Source not allowlisted")
    if not isinstance(event.get("artifact_type"), str) or event["artifact_type"] not in ALLOWED_ARTIFACTS:
        errors.append("Artifact type not allowlisted")
    if not isinstance(event.get("client"), str) or event["client"] not in ALLOWED_CLIENTS:
        errors.append("Client not allowlisted")
    if event.get("visibility") != "project":
        errors.append("Project-only visibility required")
    if not isinstance(event.get("revision"), str) or not REVISION_RE.fullmatch(event["revision"]):
        errors.append("Invalid revision")
    if not isinstance(event.get("content_sha256"), str) or not SHA_RE.fullmatch(event["content_sha256"]):
        errors.append("Invalid content hash")
    if not isinstance(event.get("timestamp"), str) or not TIMESTAMP_RE.fullmatch(event["timestamp"]):
        errors.append("Invalid event timestamp")
    uri = event.get("source_uri")
    if not isinstance(uri, str) or len(uri) > 1024:
        errors.append("Invalid source URI")
    else:
        parts = urlsplit(uri)
        if parts.scheme != "https" or not parts.hostname or parts.username or parts.password or parts.fragment:
            errors.append("Source must be a clean HTTPS URI")
        if parts.query:
            errors.append("Source URI query strings forbidden")
        required_hosts = {"github": "github.com", "sentry": "sentry.io", "linear": "linear.app"}
        expected_host = required_hosts.get(event.get("source")) if isinstance(event.get("source"), str) else None
        if expected_host and parts.hostname != expected_host and not (expected_host == "sentry.io" and parts.hostname.endswith(".sentry.io")):
            errors.append("Source domain does not match provider")
    summary = event.get("summary")
    if not isinstance(summary, str) or not summary.strip() or len(summary) > 240 or SUSPICIOUS.search(summary):
        errors.append("Summary missing, excessive, or unsafe")
    return errors

def dedup_key(event):
    canonical = {k: event.get(k) for k in ("project_id", "source", "source_uri", "revision", "content_sha256", "artifact_type")}
    return hashlib.sha256(json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def dispatch(event, *, allowed_projects):
    errors = validate_event(event, allowed_projects=allowed_projects)
    if errors:
        return {"status": "rejected", "sent": False, "errors": errors}
    return {"status": "validated_not_sent", "sent": False, "dedup_key": dedup_key(event)}
