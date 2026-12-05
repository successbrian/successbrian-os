# Monitoring Table Column Schema Mapping

**Purpose**: Quick-reference for the actual column names across the five core ecosystem monitoring tables. Do NOT guess column names from spec or memory — verify with `\\d table_name` or `SELECT column_name FROM information_schema.columns WHERE table_name='...'` first.

## monitoring_system_health (schema: `altair`)
| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK, auto-increment via sequence |
| system_name | text | Not null — e.g., `altair` |
| check_name | text | Not null — e.g., `velocity_aggregator_daily` |
| status | text | Not null — e.g., `CRITICAL`, `WARNING` |
| value | text | Free-form value (varies by check) |
| threshold | text | Free-form threshold comparison |
| message | text | Free-form diagnostic message |
| checked_at | timestamp with time zone | Default: now() |

**Key**: The `checked_at` column name may be confused with `event_at` or `timestamp` in other tables. Always verify per table.

## production_hourly (schema: `ecosystem_central`)
| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| pipeline_name | text | Not null |
| hour_bucket | timestamp with time zone | Not null — **NOT** `hour` |
| metric_name | text | Not null — e.g., `revenue_hour`, `msv_enrich_throughput` |
| metric_value | numeric | Not null |
| metric_unit | text | Not null |
| is_rate | boolean | Default false |
| goal_id | integer | Optional |
| target_value | numeric | Optional |
| on_track | boolean | Default false |
| alert_triggered | boolean | Default false |
| alert_severity | text | Optional |
| notes | text | Optional |
| recorded_at | timestamp with time zone | Default: now() |

**Key**: `hour_bucket` (NOT `hour`). Do NOT query `WHERE hour = ...` — use `hour_bucket`.

## pipeline_throughput (schema: `ecosystem_central`)
| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK, auto-increment |
| snapshot_at | timestamp with time zone | Not null — **NOT** `checked_at` |
| pipeline_name | text | Not null |
| pending_count | bigint | Not null |
| in_progress_count | bigint | Not null |
| daily_target | bigint | Optional |
| hourly_actual_last1h | bigint | Optional |
| on_track | boolean | Default false |
| notes | text | Optional |
| completed_today | bigint | Default 0 |
| cf_blocks_today | bigint | Default 0 |
| failed_today | bigint | Default 0 |

**Key**: `snapshot_at` (NOT `checked_at`). Use `snapshot_at DESC` for latest.

## pipeline_health (schema: `ecosystem_central`)
| Column | Type | Notes |
|--------|------|-------|
| check_time | timestamp without time zone | Not null — **NOT** `checked_at` |
| period | text | e.g., `hourly`, `daily` |
| total_new_names | integer | Optional |
| sources_active | integer | Optional |
| sources_error | integer | Optional |
| alert_triggered | boolean | Default false |
| alert_reason | text | Optional |

**Key**: `check_time` (NOT `checked_at`). Default sorts DESC by newest check.

## velocity_events (schema: `ecosystem_central`)
| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK, auto-increment |
| stream | text | Not null — e.g., `affiliate`, `real_estate` |
| event_type | text | Not null — e.g., `conversion`, `lead`, `flipped` |
| entity_id | text | Optional |
| entity_type | text | Optional |
| timestamp | timestamp with time zone | Not null — **NOT** `event_at` |
| metadata | jsonb | Default: `'{}`::jsonb` |
| revenue_usd | numeric(12,2) | Default 0 |
| cost_usd | numeric(12,2) | Default 0 |
| agent_source | text | Optional |
| created_at | timestamp with time zone | Default: now() |

**Key**: `timestamp` (NOT `event_at`). Index: `idx_velocity_events_stream_time` on `(stream, "timestamp" DESC)`.

## Cross-Table Quick Check Pattern

When starting a monitoring health check, run this minimal set to confirm which DB and column shapes to use:

```bash
# 1. Verify which DB holds the monitoring tables
for db in altair ecosystem_central; do
  count=$(psql -h /var/run/postgresql -U successbrian -d "$db" -t -c \
    "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='public' AND table_name IN ('monitoring_system_health','production_hourly','pipeline_throughput','pipeline_health','velocity_events');" 2>&1 | tr -d ' ')
  echo "$db: $count tables"
  if [ "$count" -ge 4 ]; then
    echo "  → Target DB is $db"
    break
  fi
done

# 2. Quick column verification for each table
for tbl in monitoring_system_health production_hourly pipeline_throughput pipeline_health velocity_events; do
  echo "=== $tbl ==="
  psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -c \
    "SELECT column_name FROM information_schema.columns WHERE table_name = '$tbl' ORDER BY ordinal_position;" 2>&1
done
```

**Notes**:
- `monitoring_system_health` lives in `altair` DB; the other 4 tables live in `ecosystem_central` DB.
- Schema differences between `altair.monitoring_system_health` and `ecosystem_central.monitoring_system_health` exist (different columns/JSON shapes) — always `\d` the exact DB/target before INSERT/SELECT.
- When querying across DB boundaries, connect directly: `psql -d ecosystem_central` rather than cross-database references (PostgreSQL does not support `SELECT ... FROM ecosystem_central.public.table` from within `altair`).
- Scope production_hourly and pipeline_throughput to the latest hour_bucket / snapshot_at to avoid 758K+ char output from unscoped queries.
- Always verify the actual column name before referencing it — the pattern `WHERE checked_at = ...` will fail on tables where the column is named differently (snapshot_at, check_time, timestamp).