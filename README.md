# HillStreet Master Runner

Central configuration for a **GitHub organization-scoped** self-hosted runner, usable by separately approved `hillstreet-ph` repositories for shell-based workflows.

> **Not a way around GitHub billing restrictions.** Jobs may not be scheduled while the organization's Actions service is restricted. Running a 24/7 Railway service also consumes Railway resources and may incur charges.

## Runtime design

- `Dockerfile` uses GitHub's official Linux runner container image with curl, jq and git.
- `entrypoint.sh` requests a **fresh organization registration token** at startup. Never save an expiring `RUNNER_TOKEN` in Railway variables.
- Runner labels: `self-hosted`, `linux`, `x64` and custom `hillstreet-railway`.
- A unique runner name is derived from `Master Runner` plus an instance identifier.
- **Railway is not a Docker-in-Docker environment.** Do not assign Docker build, Docker container action, `container:` or `services:` jobs to this runner.

## Railway target

The dedicated Railway service is deployed, but end-to-end runner operation and GitHub runner-group policy have not been verified:

- Project: **master-runner** (`7edb2297-8141-4fe4-92a9-803e184c9d4d`)
- Environment: **production** (`7e946ec6-cc4d-4372-91e7-32791e9b838a`)
- Service: **Master Runner** (`ab378bb8-87d4-4064-81b8-e18317aafdbc`)

This is **not** the live `open-box` application service.

## Before activation

1. Verify that GitHub Actions jobs can still be scheduled despite the current billing lock. An online runner does not override account restrictions.
2. In organization **Settings → Actions → Runner groups**, restrict access to specifically approved repositories. Do **not** allow all repositories or untrusted PR workflows indiscriminately.
3. Create a **fine-grained GitHub access token** with organization **Self-hosted runners: Read and write** permissions. Store it privately as `GITHUB_RUNNER_PAT` on the dedicated Railway service. Do **not** paste the token in source control or chat.
4. Set `RUNNER_ORG=hillstreet-ph` and `RUNNER_LABELS=hillstreet-railway` on the runner service. Configure Railway's source as this repository, with the root `Dockerfile`. Do not connect or redeploy the production Open-Box site.
5. Confirm Railway's billing and resource budget **before activating a continuous service**. Begin with one replica and nonproduction shell-only tests.
6. Confirm the runner becomes **Idle** at https://github.com/organizations/hillstreet-ph/settings/actions/runners. Run one approved smoke workflow before routing production jobs.

## Per-repository opt-in

Only use on a repo that has been explicitly approved for this runner group:

```yaml
name: Master Runner smoke test
on: workflow_dispatch
permissions:
  contents: read
jobs:
  smoke:
    runs-on: [self-hosted, linux, x64, hillstreet-railway]
    timeout-minutes: 5
    steps:
      - uses: actions/checkout@v4
      - run: echo "Runner connected"
```

## Operational limitations

- A non-ephemeral runner executes successive jobs, one at a time, until stopped. It is not serverless or free 24/7 on Railway.
- Isolation between jobs is limited: do not run untrusted code and sensitive production jobs on the same persistent worker.
- GitHub organization administrators must authorize runner group and repo access. The connected GitHub plugin currently lacks confirmed organization runner administration.
- A force-killed runner may leave an offline runner record needing cleanup.
- Use Railway-native Git builds, a remote image builder, or a separately secured VM for Docker image publishing; the current Open-Box Docker workflows are not compatible with Railway runner jobs as written.

## Verification

Run `bash tests/smoke.sh` to perform static configuration checks. Passing this test does not prove GitHub registration, Railway deployment, job scheduling, or cost status.

## Verified runner and Docker Hub status (2026-11-23)

- Railway service **Master Runner** is connected to `hillstreet-ph/master-runner` on `main`, and its latest deployment status was **SUCCESS**.
- Runtime logs show that GitHub assigned the runner an Open-Box Docker job. The job **failed** at `docker/setup-buildx-action@v3` because no Docker daemon socket is available.
- The legacy `RUNNER_TOKEN` still appears in Railway variable names but is no longer used by this repository's entrypoint. Remove it through a secure Railway settings review after confirming it is unreferenced.
- `GITHUB_RUNNER_PAT` appears in Railway's variable names, but a value's presence does not prove sufficient GitHub organization permissions. An exposed token should be replaced with a least-privilege one.
- GitHub organization runner listing is not authorized by the connected GitHub app (HTTP 403), so current runner-group membership and online state cannot be verified through that connector.
- Docker Hub's existing `hillstreet/open-box` image repository was found. Image **publishing** from this runner is not configured, and Docker Hub's paid Autobuild feature must not be enabled as a free solution.
- Review `docs/PROJECT_ROLLOUT.md`, `docs/DOCKER_HUB.md`, and `templates/repository-smoke.yml` before opting in any repository.

## Organization vs personal runners and duplicate registrations

See [Runner identity and deduplication](docs/RUNNER_IDENTITY_AND_DEDUP.md) for the verified organization runner IDs, a safe stale-registration cleanup procedure, scope limits for personal repositories, and the required credentials and cost gates.
