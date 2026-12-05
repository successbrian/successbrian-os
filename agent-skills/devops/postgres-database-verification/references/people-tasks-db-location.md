# people.tasks Database Location

The `people.tasks` table used by enrichment service monitoring is in the `people_unified` database — NOT `altair` or `leads_db`.

```sql
-- Check pending vera_enrich tasks
SELECT COUNT(*) FROM people.tasks
WHERE task_type = 'vera_enrich' AND status IN ('pending', 'running');
```

Connection: `psql -h /var/run/postgresql -U successbrian -d people_unified`

**Task type**: Use `'vera_enrich'` ONLY. Do NOT include `'vera'` — it doesn't exist and breaks index usage on the 10.2M-row table.
