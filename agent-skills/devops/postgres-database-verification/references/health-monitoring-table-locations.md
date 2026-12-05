# Health Monitoring Table Locations

**Critical**: Health monitoring tables live in **ecosystem_central**, NOT altair or other databases.

## Table → Database Mapping

| Table | Database | Schema | Notes |
|-------|----------|--------|-------|
| monitoring_system_health | ecosystem_central | public | System health check log |
| production_hourly | ecosystem_central | public | Hourly production metrics (columns: pipeline_name, hour_bucket, metric_name) |
| production_daily | ecosystem_central | public | Daily production metrics |
| production_alerts | ecosystem_central | public | Production alert log |
| pipeline_throughput | ecosystem_central | public | Pipeline throughput snapshots (columns: snapshot_at, pipeline_name, pending_count) |
| pipeline_health | ecosystem_central | public | Pipeline health checks (columns: check_time, sources_active, sources_error) |
| pipeline_metrics | ecosystem_central | public | Pipeline metric log |
| velocity_events | ecosystem_central | public | Revenue velocity events (columns: stream, event_type, timestamp) |
| velocity_metrics | ecosystem_central | public | Velocity metrics |
| velocity_alerts | ecosystem_central | public | Velocity alerts |

## Connection Pattern

These queries require connecting to ecosystem_central directly — NOT altair:

```bash
# CORRECT — connect to ecosystem_central
psql -h localhost -p 5432 -U successbrian -d ecosystem_central -c "SELECT * FROM monitoring_system_health ORDER BY checked_at DESC LIMIT 5;"

# WRONG — these tables don't exist in altair
psql -h localhost -p 5432 -U successbrian -d altair -c "SELECT * FROM monitoring_system_health;"
# → ERROR: relation "monitoring_system_health" does not exist
```

## Cross-DB Discovery

When a health monitoring table returns "relation does not exist," check ecosystem_central first:

```sql
-- Find which database has a specific table
SELECT datname FROM pg_database WHERE datname IN ('altair', 'ecosystem_central', 'people_unified', 'leads_db');

-- Then connect to the right DB:
-- psql -h localhost -p 5432 -U successbrian -d ecosystem_central
```

## Altair Equivalent

The altair database has `system_health_checks` (different schema, different columns) as its health check table. Don't confuse the two — they serve different purposes and have different column names.
