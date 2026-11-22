# HillStreet organization-wide CI rollout

## Source-of-truth inventory (2026-11-23)

The GitHub connector listed **30** visible repositories in `hillstreet-ph`, including **7 archived repositories** and live repositories with workflows. The table lists selected repositories' existing workflow file counts.

| Repository | Existing workflow files | Approach |
|---|---:|---|
| open-box | 21 | Docker build currently fails on Railway runner; use external builder |
| open-connect | 35 | Audit CI/runtime secrets before introducing opt-in tests |
| open-system | 64 | Large platform matrix: keep native OS and external infrastructure jobs |
| open-claw | 133 | Android/macOS/iOS/matrix jobs cannot migrate to a Linux-only Railway worker |
| open-teleset | 9 | Review release and Cloudflare deploy contracts |
| open-tgate | 8 | Review release and production deploy contracts |
| open-gateway | 40 | Keep native specialized jobs until tested |
| open-automation | 109 | Keep high-volume image/release workflows separate |
| open-trade | 9 | Only non-financial CI checks are in scope; no trading automation |
| open-command | 3 | Candidate for manual shell-only smoke |
| master-runner | 0 on main before draft PR #2 | Central configuration and smoke tests |

Counts reflect the connector listing at audit time; they are not resource-usage measurements.

## Automatic future-repository onboarding: secure approach

Do **not** grant persistent runner access automatically to every new repository. Configure a reusable **repository creation checklist** and require an owner to approve each repository's runner-group access first. For public repositories, PRs from forks may execute untrusted code, so never run them with sensitive secrets on the persistent shared runner.

Recommended allowlist: explicit IDs of reviewed repositories, not a wildcard.

### Standard phases

1. **Read-only inventory:** inspect workflows, runtime, secrets metadata (names only), runner OS requirements, Docker actions, dependencies and billing.
2. **Owner approval:** add a repository to the restricted organization runner group with the GitHub organization account; confirm no untrusted PR execution and no excessive concurrency.
3. **Smoke test:** copy `templates/repository-smoke.yml` to the approved repo and run manually using GitHub Actions `workflow_dispatch`.
4. **Migration:** move only compatible Linux shell jobs, one by one. Keep existing GitHub-hosted/macOS/Windows/container jobs unchanged until alternative builders exist.
5. **Docker publish:** use a separately secured Docker-capable builder, authenticate using builder secrets and publish immutable full-commit tags to Docker Hub. Do not use Docker Hub's paid Autobuild service.
6. **Gate releases:** test, scan, approve deployment and verify health/rollback before changing production.
7. **Record results:** document runner time, job success, cost and security findings; expand only after verification.

## Current blockers

- Organization Actions policies / runner groups API returns HTTP 403 to connected GitHub app. Organization owner must authorize runner group administration.
- Previously pasted GitHub PAT and temporary runner registration token are exposed; replace the PAT with a least-privileged credential through GitHub and Railway's secret UI.
- Railway server runtime is a separate potential paid resource, and a 24/7 runner is not serverless.
- Docker Hub image build on Railway failed on missing /var/run/docker.sock. Docker Hub Autobuild is not a free alternative.
- GitHub billing restriction remains unresolved; runner registration or a successful historical job is not a guarantee of future scheduling.
- Existing `open-box` production service is isolated and must not be reconfigured to serve CI jobs.
