# Qoder and Teamily — AI Agent Brain clients

The parent is `master-hillstreet`; Hong Kong (`ap-hongkong`) remains the target for any later approved Tencent deployment.

## Existing services, no new server

- **Qoder** is present on the authorized Mac. Installed the verified `@tencent-adm/tencent-lighthouse-expert` SkillHub package into its existing `~/.qoder/skills` directory. Its SKILL.md hash matches the currently installed Codex, OpenCode and OpenClaw skill files.
- **Teamily** has an existing `teamily-runtime` service (`4fbe7a4e-6376-451f-8c4d-8e9acf5daf5a`) in the existing `open-system` Railway project (`d42d3394-bffe-442b-ba37-e1d2bf55edce`) and a dedicated `teamily-runtime-data` volume.
- Teamily's AI Engineer plugin exists but a bounded readiness query returned an error. No Teamily-to-brain API integration can yet be claimed.
- The existing Docker Hub `hillstreet/ai-agent-brain:latest` image has a verified `linux/arm64` manifest. A running backend or healthy API is **not** verified. Do not create or deploy a duplicate brain service.

## Shared knowledge without shared credentials

Use the brain as a **project-scoped knowledge index**, not a common unrestricted secret vault. Approved project knowledge flows:

```text
GitHub / Sentry / Linear / approved agent results
        -> scoped ingest with provenance, access-control and idempotency
        -> versioned per-project knowledge
        -> optional Agent Brain retrieval interface (after runtime verification)
        -> Codex, OpenCode, OpenClaw, Hermes, Qoder, Teamily
```

Rules:
- One canonical agent-brain reference. No extra brain per IDE/agent.
- Preserve separate Teamily, Hermes and OpenClaw state volumes.
- Project-specific scoped identities, read/write grants and audit logs. Never merge credentials, browser sessions, private agent memory or unrelated client data.
- Each artifact includes `project_id`, source URI, source revision, timestamp and access class. Enforce idempotent ingest; do not overwrite competing updates without review.
- The proposed sync is **disabled** until the brain API/schema, target runtime architecture, auth, backup/restore, consumer API compatibility and e2e tests are verified.
- Keep all existing Railway and Supabase services running pending validated Hong Kong cutover. Do not purchase a Tencent host or create a production webhook just for a configuration test.

## Rollout gates

1. Confirm Qoder's supported native MCP/skill discovery mechanism. Presence of files does not prove Qoder loaded them.
2. Confirm Teamily runtime's API contract and credential scope using authorized read-only access. Its AI Engineer plugin call currently returns an error.
3. Confirm Agent Brain image architecture, runtime health, data schema and persistence; build/provision no new infrastructure without approved costs.
4. Add a tested non-secret reference document to a single project; retrieve independently from Qoder and Teamily; assert project access isolation.
5. Verify audit trail and rollback; enable batched or event-driven sync only after successful tests.

**Implementation now:** Qoder skill installed; Teamily runtime inventoried; config/architecture staged in GitHub. **Not implemented:** Teamily or Qoder live brain sync, cross-client automatic memory propagation, Tencent runtime deployment, or new subscriptions.
