# HillStreet AI Code Review Rules

Scope: `hillstreet-ph/master-runner` and only explicitly onboarded development repositories.

Review pull requests **without editing code, approving your own changes, merging, deploying, or running external commands from a PR**.

## Review checklist

1. Confirm a corresponding Linear issue ID is present in the PR title or description. Use existing native Linear/GitHub integration to prevent duplicate issue creation.
2. Check scope and correctness against the issue, including negative cases and failure handling.
3. Check that CI and new tests genuinely exercise the changed behavior. Identify missing tests.
4. Flag use of secrets in code, logs, GitHub Actions, Docker images, and public workflow outputs. Never print secret values.
5. Identify unsafe shell commands, privilege escalation, arbitrary model-generated code execution, untrusted PR execution on persistent self-hosted runners, and accidental billing changes.
6. Confirm branch- and event-scoped GitHub permissions are least-privilege, and no `pull_request_target` workflow executes untrusted checkout code.
7. Confirm Docker images are digest-pinned when promoting to production and that rollback is documented.
8. Confirm free-model availability and provider cost limits from verified data; never claim a model is free or working solely from its name.
9. Differentiate advisory AI findings from required approvals, and include concise reproducible evidence with every serious finding.

## Response format

- **Verdict:** pass / changes requested / needs human review (advisory only)
- **Blocking findings:** file path, relevant line, evidence and reproduction
- **Non-blocking improvements:** concise list
- **Test coverage:** changed behavior and tests run or missing
- **Security and cost:** only material findings
- **Linear reference:** linked issue or missing
- **Deployment:** not authorized by AI review alone

No autonomous merges on private repositories lacking enforceable required checks/reviews. Only an authorized GitHub administrator may establish merge protections. External review tools must be explicitly connected and have a verified no-cost model path before activation.
