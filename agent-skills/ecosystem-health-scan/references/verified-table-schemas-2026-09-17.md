# Verified Table Schemas — 2026-09-17

**WARNING**: These schemas were verified by direct `\d` inspection on 2026-09-17. They OVERRIDE any column layouts documented elsewhere in this skill.

## public.monitoring_system_health (altair DB)
Verified: `id (int PK), check_name (varchar100), status (varchar20), details (jsonb DEFAULT '{}'), checked_at (timestamptz DEFAULT now())`

**NOT the `system_name, value, threshold, message` layout** documented in `references/pipeline-health-check-queries.md` — that layout is STALE/INCORRECT.

**Stale entry check (>30 min)**:
```sql
SELECT id, check_name, status, checked_at,
  EXTRACT(EPOCH FROM (now() - checked_at))/60 as age_minutes
FROM public.monitoring_system_health
ORDER BY checked_at DESC;
```

**Insert pattern** (verified working):
```sql
INSERT INTO public.monitoring_system_health (check_name, status, details, checked_at)
VALUES ('check_name', 'CRITICAL', '{"key": "value"}'::jsonb, now());
```

## Table Existence Status (2026-09-17)
| Table | Exists in altair? | Status |
|-------|-------------------|--------|
| public.monitoring_system_health | YES | Active, columns: id/check_name/status/details/checked_at |
| production_hourly | NO | MISSING — 4 monitoring tables missing from schema |
| pipeline_throughput | NO | MISSING |
| pipeline_health | NO | MISSING |
| velocity_events | NO | MISSING — last known event 2026-07-19 (61 days stale) |
| altair.system_health_checks | YES (altair schema) | Owned by postgres user — successbrian gets permission denied |

## Escalation Path Verified (2026-09-17)
- **A2A hub at 100.118.196.66:18087**: Does NOT support a2a/send from altair (returns "Method not found"). Knowledge_bridge table is the working escalation path to meghan-alpha.
- **knowledge_bridge**: INSERT INTO public.knowledge_bridge (target, source, message, created_at) — target='meghan-alpha' for escalation, target='all' for broadcast.

## Notes
- velocity_aggregator.py connects to ecosystem_central (not altair). Verify target DB before querying.
- Cross-DB queries fail — connect directly to the target database.
- Column names in references/pipeline-health-check-queries.md are STALE for existing tables and phantom for missing tables. Always verify via information_schema.columns or \d.
