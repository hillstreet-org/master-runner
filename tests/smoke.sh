#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

bash -n entrypoint.sh
# Current runner uses a helper to construct both org-scoped token endpoints.
grep -Fq 'https://api.github.com/orgs/${RUNNER_ORG}/actions/runners/${action}-token' entrypoint.sh || {
  echo 'Missing organization registration/removal token endpoint' >&2
  exit 1
}
grep -Fq 'api_token registration' entrypoint.sh || {
  echo 'Missing runner registration' >&2
  exit 1
}
grep -Fq 'api_token remove' entrypoint.sh || {
  echo 'Missing runner deregistration' >&2
  exit 1
}
if grep -qE '/repos/.*/actions/runners/registration-token' entrypoint.sh; then
  echo 'Repository-scoped runner is not allowed' >&2
  exit 1
fi
if grep -qE 'docker.io|/var/run/docker.sock' Dockerfile; then
  echo 'Local Docker daemon is unsupported on Railway' >&2
  exit 1
fi
echo 'smoke checks passed'
