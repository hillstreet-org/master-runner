# Master Runner — identity, deduplication and account scopes

## Confirmed inventory (2026-11-23)

- GitHub organization: `hillstreet-ph`; GitHub personal account: `master-kanor`.
- Railway project: `master-runner` (`7edb2297-8141-4fe4-92a9-803e184c9d4d`).
- Railway service: `Master Runner` (`ab378bb8-87d4-4064-81b8-e18317aafdbc`).
- Runner registration `1998` (`Master Runner-0eb40b06-564`): **Idle** in user-supplied organization runner list.
- Runner registration `1997` (`Master Runner-16e33753-caa`): displayed without a clear status. **Do not assume it is offline**.
- Both entries carry `self-hosted`, `Linux`, `X64`, `hillstreet-railway` and use organization runner group `Default`.
- Latest Railway deployment was reported `SUCCESS`; logs show a GitHub session and “Listening for Jobs”.
- Three connected GitHub authorization paths returned **403** when reading organization runner details. No runner was deleted.

## Names and scopes

**Keep the logical platform name `master-runner`.** One runner installation belongs to exactly one scope: a repository, an organization or an enterprise. A runner registered under `hillstreet-ph` cannot pick up jobs from personally-owned `master-kanor/*` repositories. Do **not** merge repository history or move ownership simply to reuse a runner.

To run jobs from both scopes on one physical host, create two **independent runner processes** with separate work directories, tokens, and registrations:

1. Organization-scoped registration to `https://github.com/hillstreet-ph`, attached to a restricted runner group and allowlisted repositories.
2. Repository-scoped registration for each selected `master-kanor/*` repository, or transfer chosen repositories to the organization only after a migration review. A single personal-account-wide runner scope does not exist.

Two concurrent registrations consume two workers, and on Railway this can increase usage charges. Start with the organization worker and verify its cost and security first; do not deploy a second process without an explicit budget check.

For future naming, target `master-runner` in documentation and service settings. **Changing the actual registered runner name requires a coordinated replacement**, since each Railway restart may use a new instance ID. Never rename by redeploying until stale registrations can be identified and removed.

## Safe deduplication procedure

1. In GitHub → `hillstreet-ph` → Settings → Actions → Runners, inspect exact IDs `1998` and `1997`. Check **Online/Idle**, **Offline**, and **Busy** status, assigned jobs, and last contact.
2. In Railway, confirm there is only one intended running replica, and no active jobs requiring the old registration.
3. Keep the registration currently servicing the Railway replica. Never delete a Busy runner or the only Online/Idle runner.
4. Only if runner `1997` is confirmed **Offline** and belongs to a previous retired replica, remove `1997` from the GitHub runner settings after owner approval. If both are Online, investigate whether an unintended second replica or external process is running.
5. Refresh the list and confirm one active organization registration, then run the shell-only smoke workflow. No automatic deletion should run while org-runner API permissions are unavailable.
6. Do not remove GitHub repositories based on similar names. `manuskills` and `manus-skills` are different repository names and need content review before consolidation.

## Credentials and Docker Hub

The user has previously exposed a GitHub PAT, a short-lived registration token, and a Docker Hub access token in chat. Rotate the long-lived credentials through their providers and update them directly in protected secret settings. Do not put them into repository files, command history, CI logs, or shared documentation.

- `GITHUB_RUNNER_PAT` must be least-privileged for the GitHub organization runner API.
- Remove legacy `RUNNER_TOKEN` from the Railway runner service **only after verifying nothing references it**.
- On a separately secured Docker-capable builder, use a newly issued Docker Hub access token and repository-limited permissions.
- A Railway-hosted Actions runner does **not** support Docker-in-Docker; the observed Docker Buildx failure was a missing Docker socket.
- GitHub Actions billing restrictions and Railway running costs still apply independently; self-hosting does not erase an unpaid GitHub balance.

## Approval gates for expansion

Allow access only to specifically reviewed repositories. Default runner group may allow broader access than intended, so verify and restrict runner-group repository access before enabling additional CI. Avoid untrusted pull-request jobs and privileged production secrets on persistent shared runners. Test personal repositories separately or first migrate selected repos under organization ownership with appropriate backups and settings reviews.
