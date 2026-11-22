# Docker Hub and organization runner integration

## Verified current state

- The dedicated Railway Master Runner service has a `GITHUB_RUNNER_PAT` variable set by name; its contents are not retrievable through the connected OAuth app.
- The Docker Hub namespace `hillstreet` has an `open-box` image repository.
- Railway logs from 2026-11-22 show a GitHub job assigned to the runner, but the Open-Box Docker job failed at `docker/setup-buildx-action@v3` because `/var/run/docker.sock` was unavailable.
- Docker Hub Automated Builds are a paid Pro, Team, or Business feature and are deprecated. Do not enable them as a free solution.

## Build and publication design

1. Keep GitHub as the source of truth for specifically approved development repositories.
2. Use Railway Master Runner for **trusted, shell-only tests** in an allowlisted runner group.
3. For Docker images, use an **independent builder with a supported Docker/BuildKit daemon** (for example, a separately authorized Tencent Linux server), after confirming infrastructure costs.
4. Store a repository-scoped Docker Hub access token **only in the builder's protected secret store**; do not paste it into GitHub files or logs.
5. Publish immutable `hillstreet/<approved-project>:<full-commit-sha>` tags. Verify digests and promote production separately; do not automatically deploy `latest`.
6. Keep the Open-Box production Railway app separate from the runner service.

## Access safeguards

- Runner group repository access requires explicit, per-repository approval. Do not enable all existing or future repositories automatically.
- Avoid public pull request events and untrusted code on a persistent shared runner; prefer an isolated ephemeral runner for those jobs.
- Never rely on Docker socket access, container actions, or `docker/setup-buildx-action` inside the Railway runner.
- The GitHub Actions billing restriction still must be resolved separately.
- A 24/7 Railway runner is not guaranteed free; review Railway usage and limits.

## Validation sequence

1. Confirm the runner is Online / Idle in `hillstreet-ph` organization settings.
2. Manually dispatch the private repo's `runner-smoke.yml` and verify the shell-only job result.
3. Check Railway usage and limit before keeping the worker continuously active.
4. Test build and publication of a harmless sample image on the independent Docker builder.
5. Approve further repository onboarding only after permissions, job isolation, and cost checks.
