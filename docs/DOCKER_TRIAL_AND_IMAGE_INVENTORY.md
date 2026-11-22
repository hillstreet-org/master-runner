# HillStreet Docker — verified assets and free-trial build plan

Audit date: 2026-11-23. Use Railway for current hosting, Tencent as a future migration destination.

## Observed Docker products

| Product | Verified account state | Purpose | Important boundary |
| --- | --- | --- | --- |
| Docker Hub | `hillstreet` namespace contains 23 repositories | OCI image registry | Publishing requires suitable, freshly rotated registry credentials |
| Docker Build Cloud | Docker advertises a seven-day free trial; no existing cloud builder or remaining build time verified for this account | Remote multi-platform Docker builds | Cloud builder, trial status, and applicable usage cap must be checked separately |
| Testcontainers Cloud | `hillstreet` dashboard displays **50 Cloud Runtime minutes remaining**, waiting for client | Container-based integration tests | Not equivalent to remote image-building minutes |
| Docker Agentic Platform | Logged-in account displays **$250 compute credit has been applied** | Short-lived, isolated AI agent sandboxes | Compute credit is not a Docker Build Cloud allocation and can be exhausted |
| Docker MCP Gateway | Connected Cloudflare, Linear, Railway and Composio servers observed in dashboard; Notion also shown connected | Authenticated agent tooling | Treat gateway URL as a credential; never add to source, CI logs or public docs |

Account-dashboard balances are observations at audit time, not guarantees of future availability. No builder, sandbox, Testcontainers cloud session, paid upgrade, or cloud job was started in this audit.

## Docker Hub applications and development images

This is a selected, neutral infrastructure inventory of **existing repositories**, not a list of images that have been deployed or tested. The entire namespace reported 23 repositories, including additional unrelated or restricted-service assets not included in this development rollout.

### Application and integration images

- `hillstreet/open-box`
- `hillstreet/open-connect`
- `hillstreet/open-system`
- `hillstreet/open-claw`
- `hillstreet/open-teleset`
- `hillstreet/open-tgate-api`
- `hillstreet/open-tgate-worker`
- `hillstreet/open-tgate` (repository initialized, image publication not verified)
- `hillstreet/open-hub` (repository initialized, image publication not verified)
- `hillstreet/open-system-sandbox`
- `hillstreet/open-automation` (repository initialized, image publication not verified)

### Shared runtime and tooling images

- `hillstreet/runners`
- `hillstreet/base`
- `hillstreet/n8n`
- `hillstreet/ai_coding`
- `hillstreet/dev_workflow`
- `hillstreet/terminal_control`
- `hillstreet/ai-agent-brain`
- `hillstreet/agent-brain-backup`
- `hillstreet/open-connect-db-archive`

These names came from a Docker Hub namespace inventory; do not infer ownership of application code, runtime readiness, or registry image integrity from the name alone.

## Docker Build Cloud: reusable, opt-in CI

The checked-in workflow `.github/workflows/docker-build-cloud.yml` is designed for approved repositories in `hillstreet-ph`. It has a **`workflow_call` trigger only**: no automatic push, pull-request, schedule or auto-deploy. It uses Docker's official GitHub-hosted CI mechanism, NOT the Railway runner's unsupported Docker socket.

### Required preconditions

1. An active cloud builder has been created in the [Docker Build Cloud dashboard](https://app.docker.com/accounts/hillstreet/cloud/builders). Cloud builder creation cannot be inferred from your free trial signup.
2. GitHub Actions account must be able to start **GitHub-hosted `ubuntu-latest` jobs**. A prior `master-runner` smoke workflow returned `startup_failure` with zero jobs; this remains a blocker.
3. For the **approved calling repository**, configure repository or organization Actions variables `DOCKER_ACCOUNT=hillstreet` and `CLOUD_BUILDER_NAME=<existing builder name>`.
4. Store a newly rotated, minimum-scope `DOCKER_ACCESS_TOKEN` in the approved caller's GitHub Actions secrets and provide it explicitly to the reusable workflow.
5. Check live Build Cloud trial usage and disable excess-usage billing before first build. A cloud builder build may still incur metered usage even if `publish=false`.
6. Approve the Docker Hub image and check its Dockerfile before any push. Use the immutable `sha-<40-character git commit SHA>` tag; do not auto-publish `latest`.
7. Keep production Railway deploys separately approved; this workflow only builds/publishes images and does not alter running services.

### Example opt-in caller workflow

Copy this example only into an approved, neutral application repository that has a reviewed Dockerfile:

```yaml
name: Cloud image build - manual
on:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  build:
    uses: hillstreet-ph/master-runner/.github/workflows/docker-build-cloud.yml@main
    with:
      image: hillstreet/open-box
      publish: false
    secrets:
      DOCKER_ACCESS_TOKEN: ${{ secrets.DOCKER_ACCESS_TOKEN }}
```

**Do not deploy this example blindly:** it is only applicable to the actual approved matching repository and will consume Build Cloud trial minutes once dispatched. Publish remains off by default.

## Testcontainers Cloud allocation

Keep the 50-minute trial for a small number of focused, container-based database or integration tests after Docker Build Cloud image-building validation. It is a separate product requiring a running Testcontainers client or compatible CI service account; it is not a replacement for image builds.

## Agentic Platform $250 credit

The Docker Agentic Platform is a separate agent/sandbox execution environment. The account has a connected MCP gateway with Cloudflare, Composio, Linear, Railway and Notion. It is not a replacement for GitHub Actions runner registration or a proven Docker Build Cloud builder. Keep sandbox jobs explicitly scoped, limited in time and approved for costs; do not run autonomous jobs that automatically consume trial credit just to exhaust it. Credit may not pay model-provider charges.

## Current blockers

- GitHub smoke workflow `startup_failure` / no created jobs.
- Exact Build Cloud builder name, billing/overage controls and remaining trial quota unverified.
- Older GitHub and Docker tokens previously pasted into chat require rotation and replacement in provider secrets.
- Railway GitHub runner does not provide Docker-in-Docker.
- Docker Agentic MCP gateway endpoint contains a secret-like component; do not print, store or register it in an exposed config.
- No Docker image was built or published in this change.

References:
- https://docs.docker.com/build-cloud/setup/
- https://docs.docker.com/build-cloud/ci/
- https://testcontainers.com/cloud/docs/
- https://docs.docker.com/agentic-platform/signup/
