# Enrichment Pipeline Orchestration with n8n

Use this pattern when several enrichment sources must run as a conditional, time-staggered workflow rather than as unrelated daemons.

## Operating Model

- n8n owns triggers, schedules, conditional routing, retries, idempotency, and reporting.
- Python/Playwright workers own scraping, browser sessions, token buckets, and heavy transformations.
- PostgreSQL owns durable state and the source of truth for writes.
- Never treat a running service or a completed task as proof of production. Measure actual rows and fields added to the downstream tables.

## Recommended Pipeline

1. MSV lookup
2. Holehe or equivalent email validation
3. Social mapping (Maigret/social profile discovery)
4. Vera only for records that still lack usable contact data
5. Identity resolution and deduplication
6. Outreach-readiness scoring and reporting

Each stage should write an event or status transition, then n8n routes only records that satisfy the next gate.

## Odd-Timing Strategy

Stagger work to avoid simultaneous CPU, browser, proxy, and database pressure:

- YouTube discovery gatekeeper: frequent lightweight check, e.g. every 15-30 minutes.
- Email validation: off-peak scheduled batch.
- Social mapping: separate off-peak window.
- Vera: last resort, typically overnight after all cheaper sources have run.
- Daily scope snapshot: fixed UTC time such as 00:05, independent of hourly throughput.

Use a concurrency budget. Pause or slow discovery when backlog exceeds a threshold; do not let a producer keep adding rows while the consumer is frozen.

## Idempotency

- Use stable source IDs where available.
- Use `ON CONFLICT` with explicit targets.
- Record attempt count and last outcome.
- Deduplicate before scrape and after scrape.
- Avoid duplicate n8n executions by using a persisted claim/lease or a unique constraint on the work item plus attempt.
- A retry must not create a second lead, person, or outreach event.

## Monitoring That Reflects Reality

Prefer write-based metrics:

- New rows in `people.people`, `people.emails`, `people.social_profiles`, and pipeline-specific tables.
- New validated emails and verified social profiles, not merely `done` tasks.
- Queue depth, oldest pending age, producer/consumer delta, and stale-processing age.
- Worker health plus DB output in the same verdict.

For huge tables, use partial indexes, materialized counters, or bounded recent windows. Avoid full-table scans and broad `LATERAL unnest()` joins in monitoring queries. If a query is slow, split it into smaller indexed statements or use a subquery/CTE with a bounded window.

## n8n PostgreSQL Import Checklist

For the Docker Postgres n8n instance:

1. Inspect the live schema before writing SQL.
2. Insert matching rows into `workflow_entity`, `workflow_history`, and `shared_workflow`.
3. Set `shared_workflow.role = 'workflow:owner'`.
4. Set `activeVersionId` to the matching history `versionId`.
5. Activate the workflow.
6. Restart n8n so webhooks are registered.
7. Verify the workflow and at least one execution after activation.

REST access uses `X-N8N-API-KEY`; basic auth is for the web UI only.

## Verification

Before reporting success:

1. Syntax-check any helper scripts.
2. Validate the systemd unit/timer with `systemd-analyze verify` and `systemd-analyze calendar`.
3. Confirm DB grants for the service account.
4. Run the helper directly once in a controlled window.
5. Confirm the local snapshot and SBOS/outbox write independently.
6. Check the next scheduled timer elapse time.
7. Report any unverified hop explicitly; do not call an integration complete when only syntax passed.

## Session-Specific Anchors

- n8n-fresno: K11-ALPHA `localhost:5678`, Docker Postgres in `n8n-db-fresno`.
- Current audit found Fresno Funnel active, CEO Brain active, and MSV Queue Manager inactive.
- YouTube daily snapshot target: 00:05 UTC; Node Zero is `srv1485029` / `100.118.196.66`.
- YouTube schema uses `subs`, not `subscriber_count`; source is stored as `extra_data->>'source'`.
- SBOS integration anchors from the audit: project ID 28 and task ID 12062.
