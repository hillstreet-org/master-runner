# Master HillStreet — Omdia Agentic AI Blueprint (2026)

Status: **staged governance configuration; not evidence of deployed autonomous agents**. Parent: master-hillstreet. English default. Tencent Hong Kong (ap-hongkong) is the future data-services destination. Existing Railway compute, Supabase and Railway PostgreSQL sources, and source volumes remain intact.

## Source traceability

This project adapts Omdia's research report *The World's Most Practical Agentic-Driven Digital Service Groups 2026*, Raymond Zhan, May 2026. The report is a research assessment, not Tencent API installation documentation.

- Page 9: five factors D1 R&D effectiveness 30%, D2 product/service reinvention 25%, D3 internal-operation excellence 25%, D4 AI stack readiness 10%, D5 organizational readiness 10%.
- Page 10: mature from reactive copilots to autonomous executors and then coordinated multi-agent orchestration.
- Pages 11 and 19: prevent agent sprawl, security failures, uncontrolled tool calls, and unmonitored token costs. Input/output filtering and tool/API readiness are prerequisites.
- Pages 16 and 20: event-triggered planning, scoped tool invocation, enterprise memory, knowledge, LLMOps/AgentOps and permission boundaries.
- Page 32: data governance first, measurable outcomes rather than the number of installed agents.

The rankings and benchmarks in the report are not measurements of HillStreet. Do not assign an Omdia performance score without actual baseline measurements.

## Target architecture

Master HillStreet GitHub governance -> existing Railway Master Runner -> separate per-project agent queues and workspaces -> optional isolated PR proposals, tests, security review and human-approved release.

Existing six agent clients: Codex, OpenCode, OpenClaw, Hermes Agent (open-system), Qoder, Teamily. One future authenticated Agent Brain for project-scoped, versioned, non-secret source references. Do not merge private agent memory or credentials across projects.

Railway continues running applications and workers. TencentDB for PostgreSQL and COS in ap-hongkong remain targets, **not verified provisioned resources**. Preserve Singapore systems and do not treat COS as live PostgreSQL or agent filesystem storage.

## Five-factor delivery scorecard

| Dimension | Weight | First deliverable | Measured verification |
|---|---:|---|---|
| D1 R&D Effectiveness | 30% | Agent-generated reviewed PR and test run | Verified actual CI job and review trail |
| D2 Product/Service Reinvention | 25% | One project-specific AI use case | End-user canary workflow success |
| D3 Internal Operation Excellence | 25% | Sentry event to Linear issue to proposed fix | Trace and incident response metrics |
| D4 AI Stack Readiness | 10% | Healthy, scoped Agent Brain and free-first routing | ACL isolation, token/cost metrics |
| D5 Organizational Readiness | 10% | Eight project scopes, controlled release policy | Change approvals, exception history |

## Workflow (candidate proposals only)

1. Intake verified GitHub/Sentry/Linear event; deduplicate with project/source/revision.
2. Gather project-specific read-only evidence; mask sensitive data.
3. Use specialized planner, code author, tester, reviewer and security-validation roles.
4. Propose a separate patch PR; prohibit unreviewed merge or production deploy.
5. Confirm actual CI run and passed job; no assumption from deployed runner status.
6. Collect explicit production approval for spending, secrets, migrations and deployment.
7. Run staged canary, health check and rollback drill.
8. Ingest approved provenance-linked project references into Agent Brain after ACL testing.

## Verified blockers as of November 23, 2026

- Master Runner Railway deployment online; GitHub Actions smoke startup_failure with zero jobs. Linear issue KAI-18 tracks the CI blocker.
- Hermes and Teamily online in existing Railway open-system project; OpenClaw service sleeping.
- Six-client knowledge sync contract is tested offline, but Agent Brain runtime and live sync are not verified; PR #19 remains draft.
- Tencent international account access and Hong Kong TencentDB/COS destination IDs not verified.
- Supabase Storage Size quota restriction and conflicting old/current accounting not reconciled; Open-Connect remains unavailable to users.
- Existing Cloudflare broad IP skip rules are ahead of protective WAF blocks on nine zones; do not weaken security as a workaround.

## Gates

P0: Prove GitHub Actions job execution and read-only Tencent international API resource inventory.

P1: Healthy authenticated Agent Brain service; project ACL and Qoder/Teamily nonsecret round-trip.

P2: Independently backed-up and restored PostgreSQL and COS migration rehearsal, compatible extensions and access controls.

P3: One Railway app canary with Tencent data, verified TLS/private networking, authentication, object parity and rollback.

P4: Expand project by project only with baseline and measured Omdia dimensions, per-project budgets and sign-off.

All paid resources, automatic production deployment, data transfer, deletion, credential rotation, shared root secrets, and WAF bypass remain forbidden without separate verified authorization.

## Verification

Run pure, offline checks from repo root:
  python3 master-hillstreet/agentic-2026/validate_blueprint.py
  python3 -m unittest discover -s master-hillstreet/agentic-2026/tests -v

Do not add a duplicate GitHub Actions workflow while CI is still blocked; after fixing KAI-18, integrate these checks with the existing runner governance.
