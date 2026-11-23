# Tencent Cloud — unified MCP, API, agent and knowledge architecture

This is the operating contract for **master-hillstreet** (English, default Tencent Hong Kong `ap-hongkong`). It is a connection inventory and secure implementation sequence, **not** proof of complete authentication or migration.

## What is verified now
- Official Tencent CloudBase International hosted OAuth MCP endpoint: `https://tcb-api.tencentcloud.com/mcp/v1`.
- On the authorized connected Mac, OpenCode 1.19.5 config was merged **without deleting or replacing other servers**. `opencode mcp list` reported Tencent CloudBase **needs authentication**.
- Existing private ChatGPT plugin v0.2.0 advertises Lighthouse expert operations via `https://lightai.cloud.tencent.com/workbuddy/mcp`, but OAuth/resource permission verification has not passed.
- Tencent's official [COS MCP project](https://github.com/Tencent/cos-mcp) supports object list, upload, download and CI processing. It is **not a general Tencent account management plane**. Do not pass keys as command-line arguments because they can leak in process listings.
- Tencent CloudBase OAuth is scoped to its selected environment; it does **not** automatically grant COS/CVM/DTS global administration.
- No verified API access is currently available in the ChatGPT session for Tencent account-wide resource inventory. The existing COS Hong Kong migration PR is merged but transfers/deletions remain disabled.

## Recommended topology
```text
master-hillstreet (governance)
  GitHub + Railway Master Runner (existing, subject to GitHub Actions availability)
    ├─ project-isolated agent queue (one per verified project)
    ├─ Sentry → Linear triage, tested PR-only fixes
    ├─ OpenCode / Codex / OpenClaw / Hermes agents (separate least-privilege grants)
    └─ Tencent agent gateway (logical, not yet deployed)
         ├─ CloudBase OAuth 2.1 MCP — official international endpoint
         ├─ Lighthouse expert MCP — plugin connection pending
         ├─ COS & CI MCP — per-bucket, limited STS role / vault
         └─ Tencent API SDK — read-only CAM inventory of existing COS/CVM/DTS
  Tencent HK destinations (not provisioned through this change)
  Singapore existing sources (retained until independently proven safe to migrate)
```

## Connection setup order — no duplicate infrastructure
1. In OpenCode, complete **Tencent CloudBase international account OAuth** for `tencent-cloudbase-intl`; use the same international Tencent account that owns the intended Hong Kong resources. An authorized browser grant is required; the config alone cannot provide it.
2. In ChatGPT, connect the existing **Tencent Cloud — HillStreet** private plugin. Do not replace it with an unrelated second plugin or assume its Lighthouse scope covers COS.
3. Use Tencent CAM **least-privilege** account/sub-user roles and short-lived STS tokens for the COS and API SDK gateway. Never embed SecretId, SecretKey, registration tokens or bearer keys in manifests, GitHub, process arguments, agent prompts, logs or generated skills.
4. Verify account identity, Hong Kong and Singapore bucket inventory, object versions/counts and current costs **read only**. Do not create paid resources merely to test authentication.
5. Only after review enable isolated agent capability bindings for each project (reviewer, planner, diagnostics, test, proposed patch). Require PR checks; use a human-reviewed gate for production cutovers, source deletion and financially significant actions.
6. Run one rollback-tested canary with non-sensitive test data. Verify restore, checksums, health, Sentry and Linear change record. Only then consider staged transfer and independent post-cutover verification.
7. Store knowledge in a versioned, source-cited inventory: API resource IDs, GitHub runbooks, official docs, Sentry incident references, Linear issue IDs, restore evidence. Put **no private user data or credentials in GitHub knowledge files**.

## Agent action policy
- **Allowed without production approval once authenticated:** read-only inventories; public docs retrieval; static checks; nonproduction tests and suggested PR fixes.
- **Guarded:** starting Tencent instances, COS object writes, DTS migration, paid model fallback, production deployments, auto-merges, IAM changes, new public endpoints.
- **Not performed:** secret rotation, deletion, migration cutover, creating paid services, deploying a Kubernetes cluster.

## Practical commands (never paste tokens)
On the connected Mac:
```sh
opencode mcp list
opencode mcp auth tencent-cloudbase-intl
```
The second command starts an OAuth login that must be completed in the provider's sign-in browser; do not paste the resulting tokens in chat.

Official reference endpoints and source:
- CloudBase international OAuth: https://docs.cloudbase.net/en/ai/cloudbase-ai-toolkit/connection-modes
- OpenCode MCP OAuth: https://opencode.ai/docs/mcp-servers
- Tencent COS MCP: https://github.com/Tencent/cos-mcp
- Tencent multi-service MCP catalog: https://github.com/TencentCloudCommunity/mcp-server
- Tencent SDK/CLI: https://github.com/TencentCloud/tencentcloud-cli

This file deliberately avoids executable cloud scripts until resource ownership, permissions, account status and budgets are verified.
