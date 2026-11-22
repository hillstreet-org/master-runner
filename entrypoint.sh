#!/usr/bin/env bash
set -Eeuo pipefail

# Organization-scoped credential. Keep it in Railway secrets, not in source.
: "${GITHUB_RUNNER_PAT:?Set GITHUB_RUNNER_PAT on the dedicated Railway runner service}"
RUNNER_ORG="${RUNNER_ORG:-hillstreet-ph}"
RUNNER_LABELS="${RUNNER_LABELS:-hillstreet-railway}"
RUNNER_NAME_PREFIX="${RUNNER_NAME_PREFIX:-Master Runner}"

if [[ ! "$RUNNER_ORG" =~ ^[A-Za-z0-9][A-Za-z0-9-]*$ ]]; then
  echo 'Invalid RUNNER_ORG' >&2
  exit 1
fi
if [[ ! "$RUNNER_LABELS" =~ ^[A-Za-z0-9_-]+(,[A-Za-z0-9_-]+)*$ ]]; then
  echo 'Invalid RUNNER_LABELS' >&2
  exit 1
fi

replica="${RAILWAY_REPLICA_ID:-${HOSTNAME:-single}}"
replica="${replica:0:12}"
RUNNER_NAME="${RUNNER_NAME_PREFIX}-${replica}"

# Fetch a new short-lived registration token on each service start.
registration_json="$(curl -fsSS --retry 3 --retry-delay 2 \
  -X POST \
  -H 'Accept: application/vnd.github+json' \
  -H "Authorization: Bearer ${GITHUB_RUNNER_PAT}" \
  -H 'X-GitHub-Api-Version: 2022-11-28' \
  "https://api.github.com/orgs/${RUNNER_ORG}/actions/runners/registration-token")"
registration_token="$(jq -er '.token' <<< "$registration_json")"
unset registration_json

./config.sh --unattended \
  --url "https://github.com/${RUNNER_ORG}" \
  --token "$registration_token" \
  --name "$RUNNER_NAME" \
  --work _work \
  --labels "$RUNNER_LABELS" \
  --replace
unset registration_token

# One non-ephemeral runner handles successive authorized shell jobs.
exec ./run.sh
