# Table Existence Pre-Flight — Mandatory Before Health Checks

## Rule
Before running ANY query against a monitoring or pipeline table, verify it exists in the connected database. Do NOT assume tables exist because a skill reference documents their columns.

## Pre-Flight Command
```sql
SELECT table_schema, table_name
FROM information_schema.tables
WHERE table_name = '<table-name>'
  AND table_schema = 'public';
```

## Common Mistake
Running health checks against `altair` database when monitoring tables live in `ecosystem_central`. The velocity_aggregator.py and most cron jobs connect to ecosystem_central. Always confirm which database your psql session is targeting.

### Cross-DB Check
```bash
# Check altair
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -c "SELECT 1 FROM information_schema.tables WHERE table_name='production_hourly';"

# Check ecosystem_central
psql -h /var/run/postgresql -p 5432 -U successbrian -d ecosystem_central -c "SELECT 1 FROM information_schema.tables WHERE table_name='production_hourly';"
```

## Escalation
If a table doesn't exist:
1. Log WARNING to public.monitoring_system_health (if it exists in current DB)
2. Push finding to knowledge_bridge targeting responsible agent
3. Do NOT silently skip the check — Brian needs to know monitoring infrastructure has gaps
