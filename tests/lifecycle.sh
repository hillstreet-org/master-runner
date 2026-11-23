#!/usr/bin/env bash
set -Eeuo pipefail
cd "$(dirname "$0")/.."
bash -n entrypoint.sh

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
cp entrypoint.sh "$tmp/entrypoint.sh"

cat > "$tmp/curl" <<'MOCK'
#!/usr/bin/env bash
case "$*" in
  */registration-token*) printf '{"token":"registration-test"}\n' ;;
  */remove-token*) printf '{"token":"remove-test"}\n' ;;
  *) exit 2 ;;
esac
MOCK
cat > "$tmp/config.sh" <<'MOCK'
#!/usr/bin/env bash
case " $* " in
  *' --url '*' --token registration-test '*) echo register >> "$CALLS" ;;
  *' remove --unattended --token remove-test '*) echo remove >> "$CALLS" ;;
  *) echo 'Bad config command' >&2; exit 3 ;;
esac
MOCK
cat > "$tmp/run.sh" <<'MOCK'
#!/usr/bin/env bash
echo listening >> "$CALLS"
exit 0
MOCK
chmod +x "$tmp/curl" "$tmp/config.sh" "$tmp/run.sh"

(
  cd "$tmp"
  export PATH="$tmp:$PATH" GITHUB_RUNNER_PAT=dummy CALLS="$tmp/calls"
  bash ./entrypoint.sh
)
[[ "$(cat "$tmp/calls")" == $'register\nlistening\nremove' ]]

# A graceful stop must deregister this runner without deleting any other ID.
cat > "$tmp/run.sh" <<'MOCK'
#!/usr/bin/env bash
trap 'exit 0' TERM
echo listening >> "$CALLS"
while true; do sleep 0.1; done
MOCK
chmod +x "$tmp/run.sh"
: > "$tmp/calls"
(
  cd "$tmp"
  export PATH="$tmp:$PATH" GITHUB_RUNNER_PAT=dummy CALLS="$tmp/calls"
  exec bash ./entrypoint.sh
) &
supervisor=$!
for attempt in {1..50}; do
  if grep -q listening "$tmp/calls" 2>/dev/null; then break; fi
  sleep 0.1
done
kill -TERM "$supervisor" 2>/dev/null || true
wait "$supervisor" || test "$?" -eq 143
grep -q '^remove$' "$tmp/calls"

echo 'PASS: successful run and SIGTERM both deregister'
