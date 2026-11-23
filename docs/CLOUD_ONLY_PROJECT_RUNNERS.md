# Cloud-only project-isolated runner design (no GitHub Actions dependency)

**Design status:** non-deployed proposal. This repository's existing `entrypoint.sh` continues to register a GitHub Actions organization runner. The current binary cannot be rebranded as a standalone CI scheduler; building this design requires a separate, tested runner mode, not a new platform subscription.

## Hard requirements

- No Mac/local runner. No Woodpecker. No new paid CI vendor, new Railway service, new subscription, unapproved usage credits or provider/model API spending.
- Reuse **existing cloud hosting** only, with per-project worker processes, isolated job queues, work directories, short-lived repository credentials and separate audit logs. Each worker process is a logical project-specific runner; it is **not** a dedicated VM, service or full security boundary.
- No GitHub Actions scheduling dependency: use verified GitHub push/PR webhooks signed with HMAC SHA-256 (or safe authenticated polling) feeding existing cloud worker queues. Webhook duplicate delivery IDs must be idempotent.
- No automatic arbitrary PR code execution on long-lived workers. PR reviews may inspect diffs but must not execute untrusted checkout scripts with tokens. Only allowlisted refs from trusted repositories may be executed in a hardened sandbox.
- Do not connect workers to gambling, trading, payment execution or other regulated production workloads via this plan.
- No production image publishing, deployment, unconditional auto-merge or secret mutation until integration checks, independent approval and rollback test succeed.

## Existing infrastructure observed

- Railway project `master-runner`: one service running `hillstreet-ph/master-runner:main` with GitHub Actions registration. A successful live deployment exists; its latest attempted manual upload failed. No additional paid services have been created for this design.
- Railway `open-box`: existing application image service. **Do not overwrite.**
- Railway `open-connect`: existing app and PostgreSQL service. **Do not overwrite.**
- Railway `open-system`: existing agent-related services. Treat as model/task helpers, not as a verified independent CI executor.
- Existing Docker engine is absent from the Railway GitHub Actions runner. Docker image builds must use a separately verified daemonless build backend or the already-approved limited Build Cloud trial, not assume local Docker sockets.
- Cloudflare Workers Free is suitable for short signature-validation and dispatch operations (subject to plan quotas), not Docker image builds or long-lived workers.

## Proposed execution topology

```text
GitHub event -> Cloudflare Worker (optional, free-tier, HMAC check)
             -> existing cloud runner job queue
                 |- open-box worker (isolated path and credential scope)
                 |- open-connect worker
                 |- open-system worker
                 '- open-claw worker
             -> checks/status with evidence -> guarded release
```

No new Railway service per project: this intentionally avoids additional always-on hosting spend. Each project gets its own **logical** worker, not a separate paid VM. Per-project dedicated service/VM isolation is a different architecture and cannot be promised free on the existing plan.

## Planned verification steps before enabling

1. Inventory available spare CPU, RAM, workspace persistence, subscription and quota on existing runner/cloud services. Ensure project workers do not exhaust the resources of production applications.
2. Implement the independent scheduler in a separate process with test-driven red/green coverage for HMAC signature rejection, replay protection, duplicate events, branch allowlists, credential isolation, and concurrency limits.
3. Verify a real cloud execution for one harmless, read-only `open-box` task without GitHub Actions, and audit the resulting status in GitHub/Linear.
4. Enable the next project one at a time only after worker isolation and costs are verified.
5. Build images only after a working Docker-daemonless backend is verified on cloud hosting or an explicitly permitted time-limited no-overage cloud trial; otherwise block publishing, not silently fall back to a paid service.
6. Allow squash auto-merge only where required checks, repository branch protections and reviewers are enforceable; never bypass GitHub policy with a personal token.
7. Add retention, cleanup, concurrent-job ceilings and project-level cancellation, then verify graceful shutdown and rollback.

`config/cloud-project-runners.plan.json` is disabled by default. It is an inventory and validation target, **not** runtime configuration and does not create or launch cloud resources.

## Cost boundaries (verified source policies)

- Railway Free offers a limited monthly resource allowance, not unlimited free compute. Existing paid hosting is not retroactively free. See https://docs.railway.com/pricing/free-plan .
- Cloudflare Workers Free has request/CPU quotas suitable for dispatch, not OCI builds. See https://developers.cloudflare.com/workers/platform/limits/ .
- Cloudflare Containers are not a no-cost substitute for dedicated CI servers. See https://developers.cloudflare.com/containers/platform/pricing/ .
- GitHub self-hosted Actions runners still require GitHub Actions scheduling. See https://docs.github.com/en/actions/concepts/runners/self-hosted-runners .
