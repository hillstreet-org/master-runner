# Master Runner cloud cutover

Master Runner can run on a Docker-capable Linux cloud VM using `deploy/compose.cloud.yml`. Use the x64 image for the existing x64 workflows. The Compose service has no inbound ports or Docker socket and is for approved, trusted shell jobs. It is a persistent service and does not isolate untrusted jobs from its registration materials.

## Release and activation

1. Verify the cloud VM and storage are covered by an approved budget. Keep the existing Railway service available until a replacement passes a job and the production owner agrees to cut over.
2. Build and smoke-test the reviewed Master Runner commit on a trusted Docker builder, publish to the approved Docker Hub repository, and record its immutable digest. Reuse the same digest during cutover and rollback.
3. Confirm GitHub Actions scheduling works and create a restricted organization runner group for approved private repositories and workflows. Set `MASTER_RUNNER_IMAGE`, `RUNNER_GROUP`, and `MASTER_RUNNER_ENV_FILE` on the cloud host. The protected file contains `GITHUB_RUNNER_PAT`. Use a dedicated token limited to runner registration and protect the file from other VM users.
4. From the repository, run `docker compose -f deploy/compose.cloud.yml config --quiet`, then `docker compose -f deploy/compose.cloud.yml up -d`. Verify the runner becomes idle and run one trusted shell smoke job before changing workflow routing. Keep Docker builds and database container tests on a separate Docker-capable validation machine.
5. Confirm the new runner survives a host restart and that it routes only approved workflows. Drain the old service before stopping it. Roll back by routing trusted jobs to the last verified runner while diagnosing the new host.

## Independent Open Connect validation

While GitHub refuses to schedule jobs, use the shared validator in [Open Connect PR #1106](https://github.com/hillstreet-ph/open-connect/pull/1106) on a disposable Docker-capable cloud machine. Run the exact reviewed commit without a publishing token. Use a separate trusted publisher to report the actual result. Keep Cloudflare for an optional webhook or monitoring layer. The Linux host executes builds, PostgreSQL tests, and browser fixtures.

## Docker MCP and SSH

Docker MCP is an optional developer integration. It is outside the runner's startup and release path. Use a trusted endpoint from the Docker account, normal endpoint validation, and protected credentials. Keep sandbox SSH access keys and Git commit signing keys in their distinct account settings.
