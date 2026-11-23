# Railway compute + Tencent Hong Kong data — staged migration contract

**Scope**: existing general-purpose Master HillStreet applications and AI agent runtimes. Keep Railway application compute and existing private state volumes. Target TencentDB PostgreSQL for operational databases and Tencent COS for object files/backups.

**Status**: configuration only. No TencentDB instance, COS destination, live TLS path or backup/restore has been verified through an authorized international Tencent account. The existing Tencent TokenHub CLI profile on the connected Mac remains the China-site `ap-guangzhou` profile and has an authentication error. No cost, service, database or credential operation has been performed.

## Why not cut over immediately?

- Tencent COS **cannot** replace a running PostgreSQL service.
- The existing Railway `open-connect` PostgreSQL 18 has its own `postgres-volume`, while Supabase `open-platform` PostgreSQL 17.6 has a separate `open_connect` schema. Both need independent ownership and data reconciliations; **never** declare one duplicate without evidence.
- Supabase `open-platform` also provides auth, Storage, Edge Functions, schedules, extensions and RLS; copying tables does not replace these APIs.
- Current Supabase quota/accounting discrepancies are unresolved. Historical reported storage is much larger than current `storage.objects` metadata. Deleting metadata may orphan billed files.
- Existing Railway app services and Hermes/OpenClaw/Teamily persistent volumes are not automatically COS objects. Preserve per-process filesystem state and use COS for backup/export or app-supported object operations.

## Project deployment pattern

```text
master-hillstreet / existing Railway projects
  ├─ Railway Master Runner (existing)
  ├─ Railway Open-Box (existing)
  ├─ Railway Open-Connect + existing Railway Postgres (retain during migration)
  ├─ Railway Open-System (existing Hermes, OpenClaw, Teamily runtimes + isolated volumes)
  └─ remaining governed projects (verify before configuring each)
                      │
       authenticated TLS + restricted egress/IP policy
                      │
       Tencent Hong Kong / ap-hongkong (not provisioned)
          ├─ TencentDB PostgreSQL (project isolation by roles/databases)
          └─ COS (private, independently verified object buckets/prefixes)
```

## Connection contract (names only; no values)

For each Railway app after an approved canary:

- `DATABASE_URL`: database-specific TencentDB URI, TLS enabled, resolved via Railway private variable/secret facility. Do not reuse one administrator role across projects.
- `PGSSLMODE`: `verify-full` when supported by app/client, with trusted CA and hostname verification.
- `TENCENT_COS_REGION`: `ap-hongkong`.
- `TENCENT_COS_BUCKET`: destination bucket **only after existing resources are verified**; this manifest contains no invented bucket name.
- `TENCENT_COS_ENDPOINT`: derive from verified bucket name and region.
- `TENCENT_COS_ROLE` or external scoped secret reference: prefer short-lived CAM/STS, do not copy static SecretId/SecretKey into repo.
- `STORAGE_BACKEND`: `cos` only for applications with proven COS support; otherwise implement/test an S3-compatible adapter and signed URL policy first.

**Network boundary:** Railway is not in Tencent VPC. TencentDB private network address does not automatically reach Railway. Establish a reviewed private tunnel/proxy or an approved TLS public endpoint with stable egress allowlisting. Avoid `0.0.0.0/0` database exposure, unknown public proxies and global root secrets. No VPN/proxy provisioned by this PR.

## Execution order

1. Verify Tencent international account identity, read-only TencentDB/COS Hong Kong inventory, pricing, versions, quotas and object ownership. Check existing Singapore COS inventory without deletion.
2. Inventory active Railway service variable **names only**, PostgreSQL sources, Supabase project dependencies, backups and file volumes across the governed project set.
3. Quote/approve any **paid** database instance, COS, DTS or network resource before creation. An existing destination should be reused when compatible.
4. Export consistent backups of each PostgreSQL source independently, plus auth, Edge Functions and COS/Supabase Storage objects as separate artifacts. Confirm backups can be restored, permissions and versions.
5. Restore to non-production TencentDB; verify extensions, roles, RLS, schema, views, sequences, row counts, indexes, references and application queries.
6. Sync COS objects with manifest/checksum parity, bucket policies and signed URL behavior; do not delete source data.
7. Validate Railway→Tencent TLS/network and connection pooling with a non-sensitive canary before making any production variable changes.
8. Switch project by project after a documented rollback, monitoring, release review and successful health+authentication tests. Keep Supabase/Railway databases and Railway volumes through the observation period.
9. Retire duplicate infrastructure only on a **later explicit instruction**, after source-independent recovery tests and cost review.

## Current verified Railway service IDs

- Open-Box: project `b65f4f52-404d-4dcb-be94-14a76f9d55ff`, app `3c9c8d2b-6677-4261-88be-11e0c4c9be2a`.
- Open-Connect: project `0a87be1b-4e00-42a2-94b6-a2f79e0eed2b`, app `bcf78b0e-a637-4382-88ce-0297dafbca63`, existing PostgreSQL `cb79d9af-8a1d-46ba-9de3-0065ab5fa6f8`.
- Open-System: project `d42d3394-bffe-442b-ba37-e1d2bf55edce`, Hermes app `5d4c2e23-6fd4-43ed-9aac-310e8b75cfff`, OpenClaw app `f2f1a533-80a1-434d-a82b-3e9d23171c1b`.
- Master Runner: project `7edb2297-8141-4fe4-92a9-803e184c9d4d`, service `ab378bb8-87d4-4064-81b8-e18317aafdbc`.

## Official reference documentation

- TencentDB PostgreSQL: https://intl.cloud.tencent.com/document/product/409
- TencentDB external connection: https://intl.cloud.tencent.com/document/product/409/34626
- TencentDB DTS migration: https://intl.cloud.tencent.com/document/product/409/64829
- COS regional endpoints: https://intl.cloud.tencent.com/document/product/436/6224

**Do not describe this GitHub plan as deployed.** All mutation gates in `plan.json` are disabled.
