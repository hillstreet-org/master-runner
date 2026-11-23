# Agent Brain: bounded multi-agent collaboration on HillStreet

Audit: 2026-11-23. **A PostgreSQL image is not an agent runtime or an MCP server.**

## Verified source inventory

- Docker Hub repository: `hillstreet/ai-agent-brain`, public, active. Registry metadata contains no source URL or description.
- Tag `latest` currently resolves to OCI index `sha256:5ff7fa1e5ccac45e03f74e050563d06f700d65eacc286a7809303d1d44c91782`.
- **Only linux/arm64** runtime manifest is advertised. ARM64 manifest: `sha256:6e37c62f55247e68ecb587624e1ec40d28af8f61ee8cfbdd66a61385e85d9d6c`. Additional `unknown/unknown` attestation manifest is not an amd64 runtime.
- On the authorized Apple Silicon Mac, the image already exists locally. Its entrypoint is `docker-entrypoint.sh`; command is `postgres`; exposed port is `5432/tcp`. Label describes a unified AI agent database; schema, roles, migrations, backup and application API are **not** verified.
- GitHub code search across connected `hillstreet-ph` repositories did not locate the image's Dockerfile or deployment-source project.
- Existing Railway `open-system` services do **not** list `ai-agent-brain` as a deployed service; creating new Railway compute or storage may increase billing.
- OpenClaw `2026.11.6` live gateway has zero `mcp.servers`; its configured model list has two OpenRouter entries, and the model CLI reported `providerOutcomes: unavailable`. Loaded plugin names are not evidence of working inference.
- GitHub `master-runner` CI scheduling remains an independent blocker even where the Railway runner itself is online.

## Intended separation of concerns

```text
GitHub/Linear/Sentry/Railway -> authorized read-only integrations -> planner/reviewer agents
                                                      |
                                     bounded task queue / approval policy
                                                      |
                                    application mediation API / MCP adapter
                                                      |
                            private PostgreSQL agent-brain database
```

The agent brain database **never** receives master GitHub PATs, provider API keys, Docker socket access or unrestricted browser/computer capabilities. Agent workers must use their own specific provider authorization and audited tools. OpenClaw and Composio need a separately verified application adapter for database operations; a PostgreSQL container alone does not expose MCP.

## Local-only Compose example

`templates/agent-brain.compose.yaml` is a reference for an isolated **ARM64 development** environment. It uses the verified immutable image digest; requires a separately supplied protected local password file; binds no public port; configures an internal-only network, persistent data volume, and PostgreSQL readiness check; and does not connect to production accounts. It intentionally has `restart: "no"` to prevent surprise continuous operation. The file must pass `docker compose config` before any runtime experiment. **It has not been deployed.**

Do not use the current ARM64-only image on the Railway x64 runner. A deliberate multi-arch rebuild requires source code, tests and an authorized Docker builder (Build Cloud trial remains unverified).

## Shared-memory application contract (design, not yet deployed)

A future adapter should implement authenticated per-project namespaces; database roles scoped per agent; task idempotency keys; immutable event/audit records; bounded memory retention; separate read/write capabilities; human-authorized production writes; encrypted transport; and backup/restore exercises.

Suggested tables (not created): `agents`, `task_runs`, `task_events`, `memory_entries`, `resource_bindings`, `approval_requests`. Every entry must have project scope, immutable identifier, author/agent identity, created/updated timestamps, and a retention policy. Do not store raw secrets or chat history in unrestricted shared memory.

## Free-first execution model

- **Planner:** available free model if runtime availability succeeds; otherwise keep tasks queued, don't silently switch to paid.
- **Builder:** sandboxed, non-production development tasks through approved GitHub/Composio integrations.
- **Verifier:** independent syntax/tests, registry digest checks and deployment evidence.
- **Release controller:** approved immutable digest and explicit budget/permission gates.
- **Monitoring:** low-frequency read-only checks; no billable resource provisioning without verified free allowance.

Set maximum request counts, concurrency, timeouts and cost ceilings **per provider** before allowing a paid fallback. Free in a model identifier is not proof of present quota or availability. ChatGPT subscription access is not an API entitlement.

## Required validation before production integration

1. Recover and review the source Dockerfile, baseline init scripts and intended database schema for the published image.
2. Prove PostgreSQL persistence and isolated backup/restore against a **separate test dataset**.
3. Validate architecture compatibility and no unexpected public port exposure.
4. Create a narrow authenticated memory/task adapter with per-project isolation and test its access controls.
5. Validate OpenClaw MCP connection to the adapter with restricted tools, not direct database admin.
6. Verify free-model requests with an explicit cost cap and failure behavior.
7. Confirm GitHub Actions scheduling, cloud builder allowance and protected provider secrets.
8. Keep Railway production and Supabase data unchanged until a verified cutover/rollback decision.

No credentials were revoked, no paid fallback enabled, and no live agent-brain service or MCP server was launched by this plan.
