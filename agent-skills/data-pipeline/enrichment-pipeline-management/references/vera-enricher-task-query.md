# Vera Enricher Task Query — DB Topology

The enrichment service monitor checks for pending `vera_enrich` tasks in `people_unified.people.tasks` (NOT `altair` or `leads_db`) to decide whether `vera_enricher.service` is idle-by-design or stuck.

```sql
SELECT COUNT(*) FROM people.tasks
WHERE task_type = 'vera_enrich' AND status IN ('pending', 'running');
```

Connection: `psql -h /var/run/postgresql -U successbrian -d people_unified`

**Critical pitfall**: Do NOT include `'vera'` in the task_type IN clause. It doesn't exist in `people.tasks` and prevents the `idx_vera_enrich_claim_opt` partial index from being used on the 10.2M-row table under load — causes statement timeout. Only `'vera_enrich'` is valid.

Index: `idx_vera_enrich_claim_opt` — query returns in ~100ms when correct.
