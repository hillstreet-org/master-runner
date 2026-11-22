# Integration release template — project: <approved-project>

## Change tracking

- GitHub pull request: <link>
- Linear issue: <identifier>
- Commit SHA: <40-character-commit-sha>
- Deployment target: <environment>

## Required checks

- [ ] GitHub PR linked to existing Linear issue (no duplicate issue)
- [ ] CI tests pass in an approved execution environment
- [ ] Dependency and vulnerability scanning reviewed
- [ ] Docker image exists at immutable commit SHA tag (when applicable)
- [ ] Image digest verified
- [ ] Sentry release attached to correct project/environment after deploy
- [ ] Production app health and rollback readiness verified
- [ ] No exposed credentials
- [ ] No paid service or resource allocation activated without budget approval

## External integration evidence

- Linear review: <link>
- Sentry project/release: <link>
- Docker Hub immutable tag/digest: <link>
- Deployment verification: <link>

Never use placeholder values in live deployments. This file is an operational template only.
