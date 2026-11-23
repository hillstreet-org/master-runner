# Durable GitHub event-delivery replay protection

**Status: tested code in draft PR, not a deployed webhook or autonomous job runner.**

The existing `event_intake.py` verifies HMAC-signed GitHub push and PR metadata for allowlisted repositories. Its original `InMemoryDeliveryRegistry` protects against duplicate deliveries only until a restart.

`durable_registry.py` introduces `SQLiteDeliveryRegistry`, a drop-in adapter with an identical `is_duplicate_or_mark` method. It stores only SHA-256 hashes of delivery IDs and expiry timestamps in an owner-only SQLite file. Atomic `INSERT ... ON CONFLICT` inside a write transaction prevents two concurrent handlers from accepting the same delivery. Database storage errors fail closed instead of claiming an event was accepted.

## Verified local tests

- First/repeated delivery and duplicate rejection after a new registry instance
- Expiry handling and different delivery IDs
- Owner-only file permissions, no original IDs stored in plaintext
- Concurrent initialization and writes across independent registry objects
- Compatibility with the existing HMAC-signed intake classifier
- Invalid ID and clock rejection, missing parent and symlink path checks

**Red/green verification:** the new tests failed when the module was absent. The first implementation failed the simultaneous-creation race test, which was fixed. Full GitHub-branch suite subsequently passed **33/33 tests** (20 original intake tests and 13 new durable-registry tests). No cloud traffic was generated.

## Production readiness gates

1. **No ephemeral storage.** The existing Railway Master Runner currently reports **no mounted volume**. Do not place the SQLite file in the normal container writable layer and claim restart-safe delivery tracking. Attach a verified, approved persistent encrypted volume, or use an approved durable external database with an atomic idempotency adapter.
2. **No network listener yet.** Deploying a webhook endpoint requires authenticated ingress, TLS, narrow route scope, HMAC secret injected through protected settings, and request size limits. Never put tokens in GitHub source.
3. **No job scheduling yet.** The validated event still returns `executed: false`. Implement a project-scoped queue, durable acknowledgement states, concurrency/timeout ceilings, command allowlisting, isolation and a kill switch before starting any execution.
4. **No trusted PR checkout.** Untrusted forks and changed PRs cannot execute arbitrary scripts on a long-lived credential-bearing worker.
5. **No automatic merge or deployment.** All production actions, paid models, database transfers and deletions require independent verified approval.
6. **Replay retention.** The TTL must exceed the expected retry window; the default is 24 hours, with a configured upper bound of 30 days. If a delivery is received after expiry, it may be accepted as new; job-level idempotency is a separate required control.
7. **No assumed cross-instance coordination.** SQLite is suitable only for one durable shared filesystem. Multiple independently scheduled Railway instances need a truly shared transactional backend such as a verified PostgreSQL service.
8. **No unverified webhooks.** Test nonsecret push events in a canary endpoint, verify duplicate/restart replay, run queue drain and rollback, then enable only one project at a time.

## Test

```sh
python3 -m unittest discover -s master-hillstreet/event-intake/tests -v
```

This change does not alter existing Railway deployments, GitHub Actions runner registration, or Tencent/Supabase connection settings. GitHub Actions startup failures are independently tracked by Linear KAI-18. The long-term deployment choice remains Railway compute plus verified Tencent Hong Kong PostgreSQL and COS, with no data cutover yet.
