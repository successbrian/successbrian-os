# Monitoring Table → Database Map

Critical reference: PostgreSQL does NOT support cross-database queries. Always connect to the correct DB before querying.

## Where Each Monitoring Table Lives

| Table | Database | How to Query | Notes |
|-------|----------|--------------|-------|
| `monitoring_system_health` | `altair` | `psql -d altair` | Has JSONB `details` column; different schema in ecosystem_central |
| `second_brain` | `altair` | `psql -d altair` | Source of truth for verified facts |
| `pipeline_health` | `ecosystem_central` | `psql -d ecosystem_central` | Columns: check_time, period, total_new_names, sources_active, sources_error, alert_triggered, alert_reason |
| `production_hourly` | `ecosystem_central` | `psql -d ecosystem_central` | Columnar metrics (pipeline_name, hour_bucket, metric_name, metric_value, ...) |
| `pipeline_throughput` | `ecosystem_central` | `psql -d ecosystem_central` | Snapshot-based (pipeline_name, snapshot_at, pending_count, in_progress_count, ...) |
| `velocity_events` | — | DROPPED (Sep 2026) | Table no longer exists. Complete data halt since Jul 11. |
| `knowledge_bridge` | `altair` | `psql -d altair` | Cross-agent messages |
| `agent_dreams` | `altair` | `psql -d altair` | Agent session dreams |

## Quick Connect Patterns

```bash
# Altair DB (monitoring_system_health, knowledge_bridge, second_brain)
psql -h /var/run/postgresql -U successbrian -d altair -c "SELECT ..."

# Ecosystem Central DB (pipeline_health, production_hourly, pipeline_throughput)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT ..."

# WRONG — cross-DB refs don't work in PostgreSQL:
psql -d altair -c "SELECT * FROM ecosystem_central.pipeline_health;"  # FAILS

# CORRECT — connect directly to the target DB:
psql -d ecosystem_central -c "SELECT * FROM public.pipeline_health;"  # WORKS
```

## Last Verified
2026-09-18 — velocity_aggregator.py daily run, ecosystem_central tables confirmed present.