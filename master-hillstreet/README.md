# master-hillstreet — Hong Kong-first governance

**Current state:** a static project/agent governance plan in the *existing* master-runner repository. It does **not** create a second orchestration service, a Kubernetes cluster, nine independently running agents, an AI model subscription, or an automatic production deployment.

## Identity and region policy

- One logical parent: **master-hillstreet**
- Default language: **English**
- Default location for **future** Tencent resources: **Hong Kong SAR**, Tencent COS/TKE region code `ap-hongkong`
- Existing Singapore production resources must be **preserved** and audited, never silently renamed, moved or deleted
- New logical aliases use `<project>-hk-<environment>-<component>`; provider-native IDs remain unchanged

## Current catalogue

This provisional nine-project engineering scope is drawn from verified GitHub repositories and available integration mappings. It is not a claim that all nine projects have working, independently deployed runners.

| Project | GitHub | Sentry | DockerHub |
|---|---|---|---|
| hillstreet | hillstreet-ph/hillstreet | hillstreet | not verified |
| master-kanor-case | hillstreet-ph/master-kanor-case | not verified | not verified |
| open-box | hillstreet-ph/open-box | open-box | hillstreet/open-box |
| open-connect | hillstreet-ph/open-connect | open-connect | hillstreet/open-connect |
| open-system | hillstreet-ph/open-system | open-system | hillstreet/open-system |
| open-claw | hillstreet-ph/open-claw | open-claw | hillstreet/open-claw |
| open-teleset | hillstreet-ph/open-teleset | open-teleset | hillstreet/open-teleset |
| open-tgate | hillstreet-ph/open-tgate | open-tgate | hillstreet/open-tgate |
| open-automation | hillstreet-ph/open-automation | open-automation | hillstreet/open-automation |

Some named Railway **projects** exist, but a project ID alone is not proof of a running service, deployed runner or working pipeline. Existing Sentry organization has 15 projects, not all of which belong to this proposed scope. Linear has the existing Hillstreet/KAI team and three currently visible project records; never invent one-per-project setup.

## Single source of truth, not duplicate runners

- `config/cloud-project-runners.plan.json` remains the existing authoritative logical runner plan for four disabled entries (Open-Box, Open-Connect, Open-System, OpenClaw)
- `master-hillstreet/config/projects.json` is the broad eight-project **inventory** with isolated queue/workspace names, all disabled
- `master-hillstreet/config/agent-policy.json` defines common review, testing, AI, release, security and budget constraints
- `master-hillstreet/scripts/validate_governance.py` checks the policy without contacting cloud APIs or modifying any resources
- `master-hillstreet/tests/test_governance.py` covers twelve invalid/valid cases

### Proposed agent delivery lifecycle

```text
GitHub PR / Sentry incident
    → project-specific queue and least-privilege scope
    → planner / reviewer / fixer / tester / security validator
    → proposed changes on a separate branch, with tests
    → verified review gates and signed release
    → existing deployment service with health and rollback checks
    → Sentry issue triage and Linear audit trail
```

This flow is **not yet activated**. Do not auto-merge unreviewed changes, pass production secrets to untrusted PRs, or grant shared Docker socket access. First verify GitHub Actions scheduling, existing Railway runner behavior and Docker build capabilities.

### Free-first AI routing

Model availability, quotas and prices are not assumed. Prefer currently verified zero-cost models and scopes; maintain capability tags for code, tools, vision and reasoning and support bounded retries. **Paid fallback, uncontrolled model-key rotation, automated provider account creation and unauthorized OAuth are disabled** pending actual entitlements and approved budgets. Do not insert previously pasted credentials into this repository, logs, Sentry or Linear.

### Hong Kong deployment choices

Do **not** provision Tencent TKE merely because nine projects exist. Managed Kubernetes can incur management, VM, load balancer and disk costs. First validate the existing Railway workloads, account billing limits, Hong Kong resource entitlements and per-project load. If a cluster is warranted later, design namespace/service-account isolation, network policies, GitOps delivery, quotas and tested backups; do not treat that future design as deployed infrastructure.

### Migration and database boundaries

- COS is object storage; Supabase is PostgreSQL/Auth/Storage; Databricks is an optional analytics/lakehouse layer
- Preserve `open-platform` and `open-operations` in Singapore until backup, independent restore, schema/integrity and cost gates pass
- Open-Box's existing migration structure lives under `hillstreet-ph/open-box/master-hillstreet/`, merged through PR #105; this governance catalog **references it** rather than duplicating production data or migrating it automatically
- Desktop and Android sources must be explicitly exported, not scanned by unattended local agents

### Verification

```sh
python3 master-hillstreet/scripts/validate_governance.py master-hillstreet/config/projects.json master-hillstreet/config/agent-policy.json
python3 -m unittest discover -s master-hillstreet/tests -v
```

Twelve tests passed in an isolated test environment before this PR was assembled. Static tests do **not** verify actual webhooks, deployment, restore, Sentry alert rules, Linear automation, Tencent account access or cloud model credits.

## P0 blockers

1. Confirm the GitHub Actions account and org runner group can actually schedule jobs; an online self-hosted runner alone does not bypass billing restrictions.
2. Inventory each project's live deploy, health, Docker builder, webhook secret scope, Sentry alerts, and Linear project mapping; do not duplicate existing resources.
3. Verify Tencent Hong Kong resources through authenticated *read-only* access and real cost/credit statements; keep Singapore current production untouched.
4. Prove one full canary with test → review → staging deploy → Sentry verification → rollback, before approving unattended production releases.
5. Record the authoritative service-by-service role of Supabase, Databricks, Railway and COS; reduce overlapping platforms **only after** successful migrations and user direction.
