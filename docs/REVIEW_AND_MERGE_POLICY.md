# Master Runner — Free-first review and merge policy

As checked 2026-11-23:
- Repository `hillstreet-ph/master-runner` is **private** on a GitHub Free organization.
- `allow_squash_merge=true`, `allow_auto_merge=false`.
- GitHub branch protection and ruleset endpoints returned **403** with the message: `Upgrade to GitHub Pro or make this repository public to enable this feature`.
- GitHub Actions manual smoke run `45081387456` remained queued with **zero jobs** at the latest direct API check.
- Railway `Master Runner` uses `hillstreet-ph/master-runner` `main` with `checkSuites=false`; once merged, a push to main can trigger deployment independently of CI checks.

## Implemented policy

- `.github/workflows/pr-quality.yml` performs free, read-only checks for shell syntax, mocked runner lifecycle and a Linear issue-key advisory.
- The GitHub-hosted `ubuntu-latest` worker is used rather than a privileged Railway self-hosted worker on pull requests.
- Workflow token receives `contents: read` only. No secret is passed to untrusted pull-request code.
- `REVIEW.md` provides AI review rules for Kilo's native Code Reviews integration or a separately authorized OpenCode reviewer.
- The workflow does **not** approve, merge, deploy, post duplicate Linear comments, subscribe to paid models, or alter billing.

## Activation prerequisites for AI review

1. Verify the repository's GitHub Actions startup restriction is resolved with a successful job.
2. Connect the official Kilo Code Reviews GitHub integration for the explicitly selected repo, or an OpenCode GitHub app according to provider docs.
3. Verify the selected free model and available quota; a service or ChatGPT subscription does **not** imply free API calls.
4. Enable reviewer only with read-only permissions and no access to production secrets. AI findings cannot substitute for human approval in protected environments.
5. Keep the existing Linear native review integration as the source of issue status rather than installing two sync bots.

## Squash merge and deploy boundary

GitHub's native auto-merge respects required reviews/checks when supported. It is not enabled here because private Free plan protection/rulesets are inaccessible. Do **not** create an unrestricted bot that calls `gh pr merge --admin`, bypasses policy, or pushes directly to main.

When eligible branch restrictions exist: allow squash-only merges, require relevant tests and an independent review, block stale approvals, then allow native auto-merge on explicitly approved PRs. Railway should have checks enabled only after GitHub CI is actually running; otherwise toggling it immediately can stall deployments.

Until those prerequisites pass, do not enable unattended squash merge or deploy of unverified changes.

Official references:
- https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/automatically-merging-a-pull-request
- https://kilo.ai/docs/automate/code-reviews/overview
- https://opencode.ai/docs/github/
