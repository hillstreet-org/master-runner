# GitHub ↔ Linear ↔ Sentry ↔ Docker Hub: integration contract

## Verified state — 2026-11-23

- Linear Review resolved `hillstreet-ph/master-runner#3`, displays the merged pull request and synchronized Codex comments. GitHub → Linear Reviews is **operational for this repository**.
- Sentry organization `hillstreet` contains Open-Box, Open-Connect, Open-System, Open-Claw, Open-Teleset and Open-TGate projects, among others. That is evidence of **Sentry projects**, not proof that GitHub source integrations or Linear alert integrations are enabled.
- The `hillstreet/open-box` Docker Hub repository exists. Docker publishing through the Railway runner is **not operational**: Docker Buildx failed because the Docker daemon socket was unavailable.
- No org-wide repository allowlist, Sentry alert-to-Linear rule, Docker builder, or GitHub personal-account runner has been validated.

## Integration architecture without additional paid products

| Event | Owner | Mechanism | Approval |
|---|---|---|---|
| GitHub PR opened/reviewed/merged | Linear native GitHub integration | Existing installed integration; link to an existing Linear issue with issue key in PR title or branch name | Organization owner controls repository access |
| Application error detected | Sentry SDK/project | Existing Sentry project configuration and application DSN | Per application |
| Significant error → Linear issue | Sentry + Linear native integration | **Optional** Sentry alert rule to create a Linear issue, only for reviewed severity/volume thresholds | Configure alert routing and test deduplication first |
| Version deployed | Sentry releases | Use the official Sentry release API or CLI from a trusted deployment system; send commit SHA and environment after successful deployment | Deploy gate |
| Container image built | Independent Docker-capable builder | Build/test on approved remote builder; publish to Docker Hub under immutable SHA tag, avoid paid Docker Hub Autobuild | Builder is separately secured; credentials private |
| Image deployed | Railway or Tencent | Pull previously verified digest, run health and rollback gates | Explicit production promotion |

## GitHub ↔ Linear

Native Linear GitHub integration is already showing code reviews for this repository. Do not create redundant webhooks or GitHub Actions jobs solely to mirror reviews.

To link a pull request to an issue, use an existing issue identifier, e.g. `KAI-123`, in the branch name or pull request title. Do not add or create duplicate issues for every commit. Enable repository access only for approved projects in the Linear GitHub integration settings.

## Sentry ↔ GitHub ↔ Linear

1. Audit Sentry Organization Settings → Integrations → GitHub and Linear for existing installations before creating anything.
2. Verify repository selection and permissions for each Sentry project. Do not assume the existence of an SDK project implies source-control integration.
3. Start with a single test project and one threshold-based alert for actionable, unresolved events. Filter by environment and group issue fingerprints. Avoid a rule that creates a Linear issue for every event.
4. Create or link a Linear issue using Sentry's native Linear integration. Preserve the Sentry URL on the issue.
5. Send release information only after verified deployment; releases need stable version identifiers matching deployed commit or image digest.

## Docker Hub free-first policy

Docker Hub Autobuild is **deprecated**, with a planned retirement on April 1, 2027. Do not enable it. Use a Docker-capable builder outside Railway when one is available within the approved infrastructure budget. Never assume a Docker Hub access token, personal GitHub token, or short-lived registration token pasted into chat is safe for reuse.

Recommended immutable image format: `hillstreet/<approved-project>:sha-<full-git-sha>`. After tests, promote a digest explicitly into Railway or Tencent. No auto-deploy of mutable `latest` tags.

## Prevent duplicates and uncontrolled automation

- Prefer one native integration per provider/workspace and one source of truth for each type of event.
- Use deterministic IDs for cross-system events: `provider + repository + commit SHA`, `Sentry issue ID`, `GitHub PR number`.
- Do not auto-close/merge issues or PRs when an external event arrives. Require verified tests and approval.
- Rate limit and deduplicate Sentry alert-created Linear issues.
- Keep one approved organization-scoped runner; `master-kanor` personally owned repositories require separate scope/registration.
- No workflows should run untrusted PR code on the persistent Railway worker.
- Keep GitHub Actions billing restrictions and Railway metered compute limits visible.
- Do not route specialized Windows/macOS/Android or Docker jobs onto the Linux-only Railway runner.

## Validation checklist

- [x] Linear Reviews can read `master-runner#3`
- [x] Sentry organization and project inventory confirmed
- [x] Docker Hub `hillstreet/open-box` repository identified
- [x] Railway GitHub runner registered and received jobs in historical logs
- [ ] Sentry GitHub source-integration installation checked
- [ ] Sentry Linear integration and alert policies checked
- [ ] GitHub runner-group repository allowlist verified
- [ ] Safe smoke workflow completed successfully
- [ ] Independent Docker-capable image builder established and tested
- [ ] Image build, digest verification and release tracking tested end-to-end
- [ ] Production deployment and rollback verified
