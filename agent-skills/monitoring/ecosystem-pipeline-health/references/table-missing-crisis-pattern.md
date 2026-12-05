# TABLE MISSING Crisis Pattern

**Confirmed 2026-09-18 and 2026-09-19**: When running pipeline health checks, 4+ core monitoring tables may be MISSING from the queried database entirely (not just stale — dropped or never created).

## Affected Tables (as of 2026-09-19 21:19 CDT)

| Table | Status | DB | Last Known |
|-------|--------|-----|------------|
| production_hourly | MISSING | altair.public | — |
| pipeline_throughput | MISSING | altair.public | — |
| pipeline_health | MISSING | altair.public | Last: 2026-09-19 18:24 |
| velocity_events | TABLE DROPPED | altair.public | Last event: 2026-07-19 |

Note: These tables may exist in ecosystem_central (PG 16) under different schemas. Always verify with \dt in the target DB before concluding data is lost.

## When Tables Are Missing

1. The monitoring_system_health table captures the crisis as JSON in its details column (this table EXISTS in altair.public)
2. Historical pipeline_health snapshots are embedded in monitoring_system_health entries
3. The health check should STILL complete — log what's found (including missing tables) to monitoring_system_health and escalate
4. Do NOT abort the health check because tables are missing — the check itself is the escalation

## Detection Query

```sql
SELECT table_name FROM information_schema.tables
WHERE table_schema = 'public'
AND table_name IN ('production_hourly', 'pipeline_throughput', 'pipeline_health', 'velocity_events');
```

If fewer than 4 results → TABLE MISSING crisis → escalate via knowledge_bridge immediately.
