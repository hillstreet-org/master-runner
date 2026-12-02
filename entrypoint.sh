#!/usr/bin/env bash
set -Eeuo pipefail

: "${GITHUB_RUNNER_PAT:?Set GITHUB_RUNNER_PAT as a protected host secret}"
RUNNER_ORG="${RUNNER_ORG:-hillstreet-ph}"
RUNNER_LABELS="${RUNNER_LABELS:-hillstreet-railway}"
RUNNER_NAME_PREFIX="${RUNNER_NAME_PREFIX:-master-runner}"
RUNNER_GROUP="${RUNNER_GROUP:-}"

if [[ ! "$RUNNER_ORG" =~ ^[A-Za-z0-9][A-Za-z0-9-]*$ ]] || [[ ! "$RUNNER_LABELS" =~ ^[A-Za-z0-9_-]+(,[A-Za-z0-9_-]+)*$ ]]; then
  echo 'Invalid runner organization or labels' >&2
  exit 1
fi

# Independent name per live instance; a clean shutdown removes its registration.
instance="${RAILWAY_REPLICA_ID:-${HOSTNAME:-single}}"
instance="${instance:0:12}"
RUNNER_NAME="${RUNNER_NAME_PREFIX}-${instance}"

api_token() {
  local action="$1" response
  response="$(curl -fsSS --retry 3 --retry-delay 2 \
    -X POST -H 'Accept: application/vnd.github+json' \
    -H "Authorization: Bearer ${GITHUB_RUNNER_PAT}" \
    -H 'X-GitHub-Api-Version: 2022-11-28' \
    "https://api.github.com/orgs/${RUNNER_ORG}/actions/runners/${action}-token")" || return 1
  jq -er '.token' <<< "$response"
}

registered=false
runner_pid=''
cleanup() {
  local status=$?
  trap - EXIT TERM INT
  if [[ -n "$runner_pid" ]] && kill -0 "$runner_pid" 2>/dev/null; then
    kill -TERM "$runner_pid" 2>/dev/null || true
    wait "$runner_pid" 2>/dev/null || true
  fi
  if [[ "$registered" == true ]]; then
    local remove_token
    if remove_token="$(api_token remove)"; then
      if ! ./config.sh remove --unattended --token "$remove_token" >/dev/null 2>&1; then
        echo 'Warning: GitHub runner deregistration failed; inspect stale registrations.' >&2
      fi
      unset remove_token
    else
      echo 'Warning: unable to fetch runner removal token; inspect stale registrations.' >&2
    fi
  fi
  exit "$status"
}
trap cleanup EXIT
trap 'exit 143' TERM
trap 'exit 130' INT

group_args=()
if [[ -n "$RUNNER_GROUP" ]]; then
  group_args=(--runnergroup "$RUNNER_GROUP")
fi

registration_token="$(api_token registration)"
./config.sh --unattended \
  --url "https://github.com/${RUNNER_ORG}" \
  --token "$registration_token" \
  --name "$RUNNER_NAME" \
  --work _work \
  --labels "$RUNNER_LABELS" \
  "${group_args[@]}" \
  --replace
registered=true
unset registration_token

env -u GITHUB_RUNNER_PAT ./run.sh &
runner_pid=$!
wait "$runner_pid"
