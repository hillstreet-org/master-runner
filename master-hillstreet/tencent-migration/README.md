# master-hillstreet — Tencent Singapore → Hong Kong

**Status: INVENTORY AND MIGRATION GATES ONLY. No resources transferred, deleted, created or cut over by this work.**

The single parent is `master-hillstreet`, English is the default language, and the default **new Tencent Cloud** region is Hong Kong (`ap-hongkong`). Existing Singapore sources (`ap-singapore`) remain usable until full backup/restore, data parity, service-dependency and rollback tests pass.

## Source inventory — previously observed, not a complete authenticated API inventory

| Singapore resource | Class | Evidence | Readiness |
|---|---|---|---|
| `open-box-backups-1531773422` | COS backup bucket | Console observed, private read/write, static website off | Content/version inventory missing |
| `open-box-tokenhub-datalake-1531773422` | COS data-lake bucket | Console observed; compression task was running at last check | Task completion and object parity missing |
| `open-box-1531773422` | Tencent CI `AiBucket` | User supplied HTTP 200 bucket creation response | Underlying COS mapping unverified |
| `dts-g24p3lhq` | Tencent DTS PostgreSQL task | Singapore; task creation completed; pay-as-you-go | No completed DB transfer or bill approval |

**Unknown Singapore services** must also be inventoried read-only: CVM, Lighthouse, CFS, CLS, SCF, TKE, VPC, DNS/SSL, managed PostgreSQL, AI extensions, storage data workflows, asynchronous tasks, snapshots and backups. Do not infer that an absent entry in this file is an empty or deletable service.

## Connectivity blocker

The available ChatGPT connectors have **not** exposed a verified Tencent Cloud COS/CVM/DTS API session. A skill installation, private plugin manifest or console URL is not equivalent to an authorized session. Do not inject previously pasted SecretId/SecretKey, Supabase service-role credentials or tokens into this repository, logs, Sentry, Linear or object metadata. Use a recognized Tencent OAuth connection or a secure least-privilege secret manager and prove account access with read-only inventory first.

## Safe regional cutover plan

1. **Inventory all Tencent regional resources:** read Hong Kong and Singapore resource IDs, ownership, COS object counts/bytes, object versions, delete markers, incomplete multipart uploads, snapshots, dependencies, active jobs, API endpoints, lifecycle and data residency requirements.
2. **Cost gate:** determine whether existing Hong Kong resources can be reused. Confirm Tencent account quotas/credits, storage costs, request fees, cross-region traffic and pay-as-you-go DTS charges. No new paid resource or network egress without a known approved ceiling.
3. **Prepare destination:** only after verification, choose private, encrypted Hong Kong COS buckets with least-privilege access. Keep original source IDs immutable. COS storage migration and relational PostgreSQL DTS migrations are separate services.
4. **Copy/reconcile:** use supported managed COS-to-COS migration/replication when approved, with resumable batch manifests, source-to-target checksums, object versions and a delta pass for live writes. Upload success is not a proof of complete data parity.
5. **Restore test:** independently restore representative backups and test Open-Box reads/writes, Supabase linkage, authentication, upstream consumers and rollback. Verify Sentry alerts and health.
6. **Switch endpoints:** only after canary and rollback tests, update approved COS integrations. Keep Railway and Supabase production sources unchanged unless independently reviewed.
7. **Singapore retirement:** only when all consumers and historical versions have been verified, no data is uniquely held in Singapore, rollback interval has elapsed and regional bill impact is known. **Never delete all region assets blindly**; version history, incomplete uploads, active resources and retained backups may matter.

## Source of truth

- `config/region-migration.json` — four known source aliases and a list of yet-to-be-inventoried Tencent service types; every destination/unverified field is **disabled**.
- `scripts/validate_region_plan.py` — offline fail-closed validator.
- `tests/test_region_plan.py` — twelve tests for no premature deletion, transfer, billing or false completion claims.
- `../config/projects.json` — overarching Hong Kong-first project governance already merged in the existing master-runner repository.

### Validation

```sh
python3 master-hillstreet/tencent-migration/scripts/validate_region_plan.py master-hillstreet/tencent-migration/config/region-migration.json
python3 -m unittest discover -s master-hillstreet/tencent-migration/tests -v
```

Tests were run in an isolated Python environment; **12/12 passed**. They validate the plan only, not cloud connectivity, storage integrity or finished migrations.

## Official Tencent guidance

- COS regions/endpoints: https://intl.cloud.tencent.com/document/product/436/6224
- COS migration / replication: https://intl.cloud.tencent.com/ind/document/product/436/36570
- Cross-region COS replication may incur transfer charges: https://intl.cloud.tencent.com/document/product/436/19237
- COS bucket deletion requires clearing all applicable objects and incomplete uploads: https://intl.cloud.tencent.com/document/product/436/7732

**No Singapore Tencent resource was deleted or migrated by this PR.**
