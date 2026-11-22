# HillStreet Testcontainers Cloud CI integration

## Verified state (2026-11-23)

- GitHub Actions repository secret `TC_CLOUD_TOKEN` created in `hillstreet-ph/master-runner`, encrypted using GitHub's public-key method. A subsequent secret metadata listing confirmed the name exists. The token value was not added to source files.
- User-provided Testcontainers Cloud `hillstreet` dashboard previously showed **50 Cloud Runtime minutes remaining** and an authorization flow waiting for a desktop client. The cloud service-account token is separate from desktop OAuth.
- Master Runner on Railway registers with GitHub, but an earlier manually dispatched smoke workflow concluded `startup_failure` with **zero jobs**. The cause has not been established; do not claim CI can schedule until a workflow job succeeds.
- This repository does not currently contain an identified real Testcontainers-based application test. No trial minutes have been spent to run this integration.

## Architecture

The reusable `.github/workflows/testcontainers-cloud.yml` is **not automatically triggered**. An eligible `hillstreet-ph/*` application repository may explicitly call it on its reviewed `main` branch, with its own authorized, encrypted `TC_CLOUD_TOKEN` secret and a concrete Testcontainers-based test command.

- Uses GitHub-hosted `ubuntu-latest`, not Railway's Docker-socket-free runner.
- Installs dependencies, starts the official `atomicjar/testcontainers-cloud-setup-action@v1`, then runs the specified integration tests on the same job.
- Caps each job at ten minutes to conserve trial allowance. The actual cloud session may use time differently; check Testcontainers Cloud usage after each run.
- Does not build Docker Hub images, deploy an application, trigger paid upgrades, or grant shared runner-group access.
- Does not run on pull requests or forks. Review calling code and its setup/test commands before execution.

## Call from an approved application's .github/workflows/ci.yml

Example below is a **template**, not a live CI deployment. Replace the setup and test commands with commands that already work in the selected application:

```yaml
name: Approved Testcontainers integration tests
on:
  workflow_dispatch:

permissions:
  contents: read

jobs:
  integration:
    uses: hillstreet-ph/master-runner/.github/workflows/testcontainers-cloud.yml@main
    with:
      setup_command: python -m pip install -r requirements-test.txt
      test_command: python -m pytest tests/integration -q
    secrets:
      TC_CLOUD_TOKEN: ${{ secrets.TC_CLOUD_TOKEN }}
```

### Secret scope is critical

A repository secret in **master-runner** is only available to workflows running in that repository. A workflow called from a different repository **does not inherit the master-runner repository secret**. The caller must have its own `TC_CLOUD_TOKEN` secret, or an authorized organization owner must configure an organization Actions secret with **selected repository access**. Do not commit, echo, or reuse an expired OAuth callback/token string.

### Local macOS desktop authorization

The Testcontainers Desktop OAuth URL uses a `127.0.0.1:12000` callback. It can only complete in the same desktop environment that started the sign-in flow. This CI repository secret and workflow do not complete the user's Mac desktop sign-in and do not need to.

## Remaining gates

1. GitHub Actions must successfully create an actual job, resolving the existing `startup_failure`.
2. Choose an approved, non-production application with existing Testcontainers integration tests and a reviewed test command.
3. Ensure its `TC_CLOUD_TOKEN` encrypted repository/selected organization secret exists (no duplicate or blanket repo access).
4. Dispatch the approved application's workflow manually, verify test output and cloud connection without leaking the token.
5. Inspect remaining Testcontainers Cloud minutes and confirm billing limits before any broader rollout.
6. Keep Docker **Build Cloud** separate from Testcontainers **Cloud**: the latter runs integration-test containers and is not a substitute for the former's image build/publish workflow.

Reference: https://testcontainers.com/cloud/docs/ and https://www.docker.com/blog/running-testcontainers-tests-using-github-actions/
