# Master HillStreet — Agent Brain and deferred Open-Connect integration

**Current mode: registered, no deployment or migration performed.** Hong Kong (`ap-hongkong`) is the default for newly approved Tencent resources. Existing Singapore Supabase and Railway workloads must remain intact during verification.

## Components and authoritative records

| Role | Existing resource | Source of truth | Activation |
|---|---|---|---|
| Shared AI agent knowledge and memory | Docker Hub `hillstreet/ai-agent-brain` | [ai-agent-brain/registry.json](ai-agent-brain/registry.json) | Disabled |
| Application/control-plane recovery | GitHub `hillstreet-ph/open-connect`, Docker Hub `hillstreet/open-connect` | [open-connect/deferred-recovery.json](open-connect/deferred-recovery.json) | Deferred |
| Migration control and regional inventory | GitHub `hillstreet-ph/master-runner` | Existing `master-hillstreet/tencent-migration/` | Read-only configuration |
| Agent permissions and per-project queues | Existing `master-hillstreet/config/projects.json` and agent-policy | Existing merged policies | Do not duplicate |

## Docker image verification

Docker Hub returned the public `hillstreet/ai-agent-brain:latest` image digest:

`sha256:aad9d64c0c49c359924653747717d8e3d6bafcdceffdaee56cc6a628ed0d06c1`

The reported image manifest currently advertises **`linux/arm64`**. The available inventory does not independently verify a `linux/amd64` variant. Do not deploy to an AMD64-only Railway or Tencent host from this image until the runtime architecture and a compatible, immutable image digest are verified.

The tag `latest` is mutable; a registry entry is **not a running service**. Confirm image trust, health checks, runtime dependencies, storage requirements, license, cost and private network policy before enabling it. The agent brain should be a shared logical component with **per-project isolation and credentials**, not an unrestricted cross-project memory store.

## Open-Connect is deliberately pending

The user reports that Open-Connect is not currently working. The existing Railway application and separate PostgreSQL service report successful deployments, but a deployment status is **not** a working application health test.

Verified existing identities:

- GitHub repo: `hillstreet-ph/open-connect`; Docker repo: `hillstreet/open-connect`.
- Railway project `0a87be1b-4e00-42a2-94b6-a2f79e0eed2b`.
- Railway app service `bcf78b0e-a637-4382-88ce-0297dafbca63`.
- Railway PostgreSQL service `cb79d9af-8a1d-46ba-9de3-0065ab5fa6f8`, with `postgres-volume`.
- Supabase `open-platform`, region `ap-southeast-1`, schema `open_connect` (three existing tables).

**Critical:** There are potentially *two* database authorities. Before migrating, inspect environment variable **names only**, map data ownership, check consistency, and reconcile the Railway PostgreSQL service separately from the Supabase `open_connect` schema. Do not assume either is an obsolete duplicate.

## Database transfer sequencing

1. Identify authoritative Open-Connect tables, upstream/downstream data consumers, secrets references, Postgres versions, extensions, roles, RLS, auth and storage dependencies. No raw production rows or credentials in Git.
2. Verify the **Tencent Hong Kong PostgreSQL destination**, whether managed TencentDB for PostgreSQL or another approved PostgreSQL service, its networking, permissions and pricing. COS can be an encrypted backup/object target; it is **not** a live SQL service.
3. Produce two independent consistent backups—Railway PostgreSQL and Supabase—including non-table dependencies, then **verify restores** on isolated environments with rollback procedures.
4. Migrate incrementally using checkpoints and schema/row-count/hash parity; retain both source systems during staged cutover.
5. Exercise application canary checks, authentication, read/write paths, queues and Sentry monitoring. Verify rollback and cost ceiling before approving production endpoint changes.
6. **Only after successful PostgreSQL migration** investigate Open-Connect application repair; do not auto-redeploy an unhealthy service or automatically remove either database.
7. After separately verified service ownership and retention, review possible duplicate infrastructure for retirement—no automatic deletion.

## Agent connections

The intended agent brain can be referenced by OpenCode/Codex/OpenClaw/Hermes using the master-hillstreet scoped architecture after runtime verification. It does not require another master-runner repository, does not replace Tencent CloudBase OAuth, and does not grant COS or database write access automatically.

## Current gates

- Agent brain runtime: **not deployed**.
- Open-Connect database migrated: **false**.
- Open-Connect application recovered: **false**.
- TencentDB Hong Kong destination: **not verified**.
- All source data preserved, no deletion or billable provisioning approved.

All additional service changes should use isolated PRs with tests, review and reversible release gates.
