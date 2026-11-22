#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
bash -n entrypoint.sh
if ! grep -Fq '/orgs/${RUNNER_ORG}/actions/runners/registration-token' entrypoint.sh; then
  echo 'Missing organization registration endpoint' >&2; exit 1
fi
if grep -qE '/repos/.*/actions/runners/registration-token' entrypoint.sh; then
  echo 'Repository-scoped runner is not allowed' >&2; exit 1
fi
if grep -qE 'docker.io|/var/run/docker.sock' Dockerfile; then
  echo 'A local Docker daemon is unsupported on Railway' >&2; exit 1
fi
echo 'smoke checks passed'
