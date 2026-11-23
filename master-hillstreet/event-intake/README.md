# Master HillStreet — signed GitHub event intake (offline foundation)

**State: implemented and unit-tested, not deployed.** This module is the beginning of a cloud-only event intake fallback for the existing Railway Master Runner when GitHub Actions scheduling is blocked. It does not create a webhook, run jobs, call external services, or open network ports.

## Current evidence and why this is needed

- Master Runner Railway service is **online**, one replica, with "Listening for Jobs" in logs.
- GitHub repository Actions are enabled, but the last five GitHub-hosted pull request workflows ended with `startup_failure`. The manual self-hosted smoke run remains queued with no jobs.
- Current GitHub credential can read repository Actions settings but receives HTTP 403 when requesting organization runner and Actions policy settings.
- The worker is **organization-scoped** (historically two organization runner identities). Zero **repository-scoped** runner registrations is not proof the organization worker is missing. Diagnosing GitHub billing/organization policies is still necessary.
- Existing `docs/CLOUD_ONLY_PROJECT_RUNNERS.md` already proposes a cloud-only fallback without GitHub Actions. This module **extends that proposal**; it does not install a parallel CI platform.

## Implemented capabilities

`event_intake.py` validates `X-Hub-Signature-256` with constant-time HMAC comparison, checks exact allowlisted repository-to-project mapping, accepts only push to `refs/heads/main` and selected PR metadata events, and validates full commit SHA and delivery identifier. It rejects untrusted ref and branch deletion, oversized inputs, malformed JSON, missing signatures, unexpected events and duplicate delivery IDs.

A successful result contains only project, event, SHA and delivery identifier; **no private payload**, no credentials and no execution flag. Every result declares `executed: false`.

### Offline verification

```sh
cd master-hillstreet/event-intake
python3 -m unittest discover -s tests -v
```

The committed GitHub branch files were fetched independently and executed on an authorized connected Mac: **20 tests passed**.

## Not yet implemented and required before a live endpoint

1. **Authenticated ingress:** review Cloudflare Worker or a verified private Railway endpoint; configure a real encrypted GitHub webhook secret directly in an authorized secret manager, never in Git.
2. **Persistent idempotency:** the current `InMemoryDeliveryRegistry` resets with the process and is for offline tests. Replace it with durable, atomic delivery IDs with retention and replay windows before production.
3. **Explicit project ACL:** reuse the existing canonical `master-hillstreet/config/projects.json` project map and restricted identities; the demo tests use only synthetic allowlists.
4. **Restricted job queue:** introduce a durable queue with timeouts, concurrency, per-project workspaces and safety limits. Do not execute arbitrary PR code on a credential-bearing long-lived runner.
5. **Controlled sandbox execution:** approved branches and commands only, no shared Docker socket, no privileged credentials in untrusted PR workspaces.
6. **Observability:** publish redacted intake/queue health to existing Sentry and Linear services, with idempotent incident correlation.
7. **GitHub output evidence:** report check status only after a real worker completes a non-production task; no fabricated successful check runs.
8. **Rollback:** kill switch, tested queue drain and restore; no new paid services or production deployment without authorization.

## Remaining independent blockers

- KAI-18 organization GitHub Actions startup failures and org-runner inspection permission 403.
- Agent Brain live API and Qoder/Teamily synchronization still unverified.
- Tencent international identity, Hong Kong TencentDB and COS resources not authenticated/provisioned.
- Supabase quota restriction and independent PostgreSQL/Storage restore work incomplete.

The intention is **one canonical existing Master Runner**, not a second runner per project or an unsupported promise of free dedicated machines. No credentials or private source data are copied into this module.
