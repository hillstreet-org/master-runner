# Master HillStreet — Agent Brain sync contract

## Current status (2026-11-23)

**Only the offline event validator is implemented.** No network sender, secrets, production memory sharing, new Tencent server or database change has been enabled. The existing AI Agent Brain container image is published but its runtime HTTP API/health has **not** been verified.

## Six allowed clients

Codex, OpenCode, OpenClaw, Hermes Agent (open-system fork), Qoder and Teamily. Registration does **not** imply successful access. Qoder's Lighthouse SkillHub file matches the other local installations. Teamily has an existing Railway service, `teamily-runtime`, within the current `open-system` project.

## Live read-only Railway findings

| Service | Latest state | Public routing | Persistence |
|---|---|---|---|
| Teamily | SUCCESS, online | No public Railway or custom domain identified | `teamily-runtime-data` mounted `/data` |
| Hermes | SUCCESS, online | Existing `open-system.space` domains | `hermes-agent-volume` mounted `/opt/data` |
| OpenClaw | SLEEPING | Existing Railway service domain | `openclaw-volume` mounted `/data` |

Sharing a Railway **project** is not evidence of one physical server. Teamily's API contract and service-to-service private reachability remain unverified. Do not add a public Teamily endpoint just for convenience.

## Knowledge events

`sync_contract.py` permits only versioned, non-secret **references** and summaries with a project scope; it does not transmit document content or agent memory. Every accepted event requires a project ID, declared source, HTTPS URI, immutable revision, content SHA-256, allowed client, project-only visibility and event timestamp.

The deterministic deduplication key includes project, source, URI, revision, content digest and artifact type. Arbitrary extra fields and raw content are rejected. `dispatch()` returns `validated_not_sent` and **never** makes a network call.

### Run tests (stdlib only)

```sh
python3 -m unittest discover -s master-hillstreet/integrations/ai-agent-brain/sync-contract/tests -v
```

After checking out the draft PR branch, 18 tests should pass. They were also run on the **actual GitHub draft-branch files** using the authorized Mac; 18 passed.

## Next operational integration gates

1. Confirm authenticated Agent Brain service exists, runtime platform, pinned image, health endpoint, storage and data schema. The published Docker image currently has a verified ARM64 platform only.
2. Confirm Teamily's private API and Qoder's supported MCP/skills API. Avoid installing a second Agent Brain into each client.
3. Use one non-sensitive sample artifact per project. Validate identity scope, indexed retrieval, duplicate-event handling, version conflicts and rollback across Qoder and Teamily.
4. Turn on ingestion per project only after ACL tests and independent backup/restore. Apply exact provider permissions rather than sharing credentials.
5. Maintain the existing blocked Hong Kong/Tencent production migration gates and Supabase source preservation. This validator is not evidence that the live knowledge graph is synchronized.

This specification is intentionally fail-closed and costs no additional hosting subscription. 
