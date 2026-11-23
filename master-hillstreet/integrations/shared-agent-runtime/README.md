# Hermes Agent and OpenClaw — shared agent runtime

One parent: **master-hillstreet**. Hong Kong `ap-hongkong` is the **future Tencent compute target**, not the current Railway service region.

## Verified existing reality

- Both **Hermes Agent** and **OpenClaw** already appear as independent services inside the existing Railway **open-system** project (`d42d3394-bffe-442b-ba37-e1d2bf55edce`).
- Hermes service `5d4c2e23-6fd4-43ed-9aac-310e8b75cfff`: current Docker image `hillstreet/open-system:v0.23.3-compat-90d3575439f3467684a8aaf362480f5da2192743`; last deployment SUCCESS.
- OpenClaw service `f2f1a533-80a1-434d-a82b-3e9d23171c1b`: image pinned to `sha256:5e1fd9c3d26840fb4fd34111315e343f2758ea4def9231334d67eaab613725ba`; last deployment SLEEPING. SLEEPING is **not proof of healthy app availability**.
- Existing volumes: `hermes-agent-volume` and `openclaw-volume`. Other services and volumes also exist within the Railway project. No assumption they can be deleted or merged.
- Services sharing a **Railway project** do not prove they share one physical host or one monthly subscription.

## Verified Lighthouse skill consistency

Via authorized Mac SkillHub, `@tencent-adm/tencent-lighthouse-expert` v1.0.0 has the **same skill file hash** on **Codex**, **OpenCode**, **OpenClaw** and **Hermes Agent** (`f29e292911d5768d12...`). This is local skill installation, **not** Tencent OAuth authorization and **not** proof that a cloud-hosted agent has the skill.

## Future Hong Kong single-host topology

```text
master-hillstreet
  └─ agent-runtime (one approved Tencent Lighthouse / CVM instance)
       ├─ open-system / Hermes Agent container
       │    └─ isolated persistent state, logs, credentials and API scope
       ├─ OpenClaw container
       │    └─ separate persistent state, logs, credentials and API scope
       └─ private authenticated routing/health layer (optional, after review)
```

Do not install Kubernetes or create a second full management plane just to run two agent processes. A single paid monthly server may reduce fixed compute fees, **but** an isolated managed database, disks, backup storage, outbound traffic and model API usage can still incur separate charges. Confirm instance architecture, CPU/RAM, memory spikes, concurrent jobs, upstream API rate limits, process supervision, gateway ports and TLS before choosing the server size.

## Required execution gates

1. Confirm which Open-System services are mission-critical and which can be hosted together; inventory all environment variable **names only**, volume mounts and data sizes.
2. Confirm the exact upstream Hermes fork, OpenClaw versions and image architecture. Do not auto-upgrade both simultaneously.
3. Create and **independently restore** state backups for both existing volumes; check read/write parity with non-sensitive fixtures.
4. Confirm Tencent account OAuth/API access, available `ap-hongkong` server capacity and monthly/traffic cost ceiling. Do not purchase without approval.
5. Deploy isolated, pinned containers on the single approved host, keeping distinct identity, least-privilege API keys, mount points, listening ports, health checks and resource quotas.
6. Test each service and cross-agent communications on private networking. Confirm security controls and Sentry/Linear integration without leaking agent memories.
7. Run reversible canary cutover; retain Railway services and volumes until restore and rollback are proven. Any subsequent duplicate-service retirement must be separately reviewed.

## Current status

**Completed:** skill install/verification on Mac, live Railway grouping inventory, shared-runtime governance plan.

**Not completed:** OAuth, Tencent host purchase, agent state migration, new host deployment, canary, automatic release, Railway cleanup.

Registry: [shared-agent-runtime.json](shared-agent-runtime.json). Credentials must be stored in authorized private secret facilities, never in this repository.
