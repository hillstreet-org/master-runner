# HillStreet — Free-first automation and Railway-to-Tencent readiness

Audit date: 2026-11-23. **Read-only inventory and proposed controls**, not proof that all applications and integrations are functioning.

## Platform inventory

| Platform | Verified from connected account | Next action / limitation |
|---|---|---|
| GitHub | 30 repositories visible in `hillstreet-ph`; 7 visible under `master-kanor` | Use approved repository onboarding, code reviews, scoped workflows; personal repos need separate runner registration |
| Railway | 14 accessible projects; current hosting | Preserve live applications; verify each service independently; keep production deploy approval |
| Supabase | `open-platform` and `open-operations`, both ACTIVE_HEALTHY | Preserve existing projects; audit schemas, backups and credentials before changing anything |
| Sentry | 15 projects in `hillstreet` | Verify actual application DSN/release mapping and GitHub/Linear integrations per app |
| Linear | Existing projects for open-claw, open-teleset and a separate trading-related project; native GitHub review sync confirmed in master-runner | Prefer existing native integration; do not duplicate notifications and issues |
| Docker Hub | Previously verified `hillstreet/open-box` and other image repos | Use external Docker-capable builder; Railway self-hosted runner cannot run Docker-in-Docker |
| Cloudflare | Connected integration present; production token returned HTTP 403 (IP location restriction code 9109) | Owner must review token network restrictions; no security bypass or DNS change attempted |
| Databricks | Connector active; root workspace status returned malformed data | Validate workspace identity/access before jobs or analytics synchronization |
| Tencent | Intended future compute/storage target; no resource provisioned in this audit | Stage and validate per service; preserve Railway until migration verification |

## Railway snapshot: selected services

- `master-runner`: service `Master Runner`, source `hillstreet-ph/master-runner` (main), latest deployment SUCCESS.
- `open-box`: service `open-box`, image `hillstreet/open-box:main-034feaa`, latest deployment SUCCESS.
- `open-connect`: app service and Postgres service both reported latest deployment SUCCESS; app source was unspecified in inventory.
- `open-system`: `teamily-runtime`, `open-system-sandbox`, `hermes-agent`, `migrate-receiver` reported SUCCESS; `OpenClaw`, `ollama`, `hermes-ollama-gateway` reported SLEEPING. Do not confuse SLEEPING with a validated success.
- Another `open-claw` Railway project was listed but its environment lookup returned Project not found; account/workspace access requires investigation.

These deployment statuses do not establish health-check success, database consistency, or end-to-end behavior.

## Standard per-project workflow

1. **Discover:** repository owner, primary language, existing CI, Sentry project, Linear project, Cloudflare route, Supabase project and Railway deployment. Record `unknown` instead of inventing missing links.
2. **Validate:** opt-in Linux shell checks, syntax/lint/test suite and vulnerability audits. Do not blindly redirect native OS, Docker, or privileged workflows onto Railway's Linux runner.
3. **Review:** GitHub PR with issue identifier for existing Linear task; require passing compatible checks and appropriate reviewer approval.
4. **Build:** publish immutable Docker images using independently authorized Docker-capable build infrastructure. No Docker Hub paid Autobuild or Docker socket in Railway runner.
5. **Deploy:** promote approved immutable image digest to Railway, then health check, monitor, and prepare rollback.
6. **Observe:** Sentry release and environment tags after deployment; thresholded alerts only, deduplicated issue creation.
7. **Record:** Linear development state, deployment evidence, SHA/digest, failure reports, and changed resources.

## Free-first and safety gates

- No new paid service, usage overage, public storage exposure, or paid security feature is implicitly authorized.
- Railway compute, egress, database and volumes are metered. Self-hosted GitHub runner job minutes do not make the server free.
- GitHub Actions account billing lock must be resolved independently; runners are not a bypass.
- No blanket `all repositories` runner-group access. Require an allowlist; for public repos never run untrusted PR code on a persistent sensitive runner.
- Secrets remain provider-side. Previously exposed GitHub and Docker Hub tokens require rotation. Do not commit them.
- Existing live production apps, databases, volumes, DNS and credentials remain unchanged until separate validation.
- Exclude payment, gaming, or real-money trading automation from any generic blanket rollout.
- The implementation must be **idempotent**: GitHub PR/issue ID, Sentry issue ID, Docker image digest and deployment ID form deduplication keys.
- Avoid irreversible auto-merge, auto-deletion, or autonomous production changes without verified checks and explicit rules.

## Tencent future transfer conditions

- Portable Docker image + configuration contract per app.
- Verified backup/restore and rollback, including any persistent Railway volume.
- Explicit database and object-store ownership; no assumption that mounted cloud drives equal backed-up storage.
- Staging Tencent service uses the same image SHA and passes tests.
- Cut over Cloudflare routes only after monitoring and data integrity checks.
- Keep Railway running for rollback until stability is demonstrated.

## Outstanding gaps

- [ ] Verify org runner-group administration and remove a stale runner only after exact status check.
- [ ] Rotate and update exposed credentials in each provider's secret UI.
- [ ] Establish a supported Docker build/push mechanism with verified free-tier or already-budgeted capacity.
- [ ] Repair Cloudflare token network restriction with owner authorization.
- [ ] Verify Databricks workspace access and actual workspace identity.
- [ ] Audit each active repository and existing workflow triggers before onboarding.
- [ ] Configure and verify application-specific Sentry/Linear release and alert mappings.
- [ ] Establish per-service cost alerts and deployment rollback tests.
