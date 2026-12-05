# Health Check Table Schemas — Verified 2026-09-07

**Database:** `ecosystem_central`  
**Context:** cron pipeline health check at 07:24 CDT discovered column-name mismatches between assumed and actual schemas.

## Verified Live Schemas

Run `\d <table>` in `ecosystem_central` to confirm before writing monitoring queries.

| Table | Actual columns | Common wrong assumptions |
|-------|----------------|--------------------------|
| `monitoring_system_health` | `system_name`, `check_name`, `status`, `value`, `threshold`, `message`, `checked_at` | `name`, `last_check_at` |
| `production_hourly` | `pipeline_name`, `hour_bucket`, `metric_name`, `metric_value`, `metric_unit`, `recorded_at`, ... | `created_at` |
| `pipeline_throughput` | `snapshot_at`, `pipeline_name`, `pending_count`, `in_progress_count`, `daily_target`, `hourly_actual_last1h`, ... | `stream`, `status`, `updated_at` |
| `pipeline_health` | `check_time`, `period`, `total_new_names`, `sources_active`, `sources_error`, `alert_triggered`, `alert_reason` | `job_name`, `status`, `last_error`, `updated_at` |
| `velocity_events` | `recorded_at` (not `created_at`) | `created_at` |

## Discovery Pattern

When a health-check query fails with `column "X" does not exist`:
1. Run `\d <table>` to inspect actual columns
2. Rewrite query against real schema
3. Verify with a COUNT or MAX query before adding to automation

## Session Evidence

- `monitoring_system_health` 44 days stale — queries against assumed `name`/`last_check_at` columns failed silently or returned stale rows
- `velocity_events` 50 days stale — assumed `created_at`; real column is `recorded_at`
- `pipeline_throughput` shows live data but with `pipeline_name`/`snapshot_at`, not `stream`/`updated_at`
- `pipeline_health` uses `check_time`/`period`/`alert_reason`, not `job_name`/`status`/`last_error`

## Rule

**Never assume health-check table schemas match naming conventions from other tables.** Always `\d` first.
