# Master Runner Cloudflare intake

This Worker records signed pushes to main from explicitly enabled repositories in the existing project inventory. It ignores pull request events and does not dispatch jobs. It stores a delivery ID, project slug, commit SHA, receipt timestamp and queue state. It keeps no raw webhook payload.

## Deployment configuration

Deploy `worker.mjs` as a bundled Wrangler module with the existing project inventory available at build time. Use a dedicated Master Runner D1 database and apply `migrations/0001_runner_jobs.sql` before enabling intake. Bind that database as `RUNNER_DB`. Keep `INTAKE_ENABLED` false until the binding and secrets are configured. Set `ENABLED_PROJECTS` to a comma-separated list of approved project slugs. Configure one Worker secret per project, for example `GITHUB_SECRET_OPEN_CONNECT`, and use its value in the corresponding repository webhook. Configure the webhook for JSON push deliveries at `/webhooks/github`.

A signed ping returns 200. A signed, eligible push returns 202 on first receipt and 200 when retried. Repeating a project and revision under a different delivery ID also returns 200 without adding a second job. If D1 is unavailable the Worker returns 503 and the delivery can be redelivered from GitHub after recovery. Disable intake by setting `INTAKE_ENABLED` to false.

For the canary, enable a single approved non-production repository already in the inventory, verify a signed ping and one eligible push, redeliver the same event, and check that D1 contains exactly one queued row. Verify an incorrect signature returns 401 and leaves the table unchanged. Do not configure production hooks until a retention policy, queue consumer, execution limits, and recovery behavior are in place.
