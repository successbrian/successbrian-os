# Postgres Load Analysis — High CPU Classification (Sep 18 2026)

When ps aux shows postgres at 50%+ CPU across multiple PIDs, classify before escalating:

## Classification Pattern (Sep 18 2026 confirmed)

```
ps aux --sort=-%cpu | grep postgres | head -10
```

| Pattern | CPU per PID | Start Time | Diagnosis |
|---------|------------|------------|-----------|
| Parallel batch UPDATES | 35-75% | Clustered (same minute) | Enrichment workers running (NORMAL) |
| Multiple INSERTs | 30-40% | Clustered | Pipeline writes (NORMAL) |
| Single sustained 100% | 100% | Days old | Possible runaway (CHECK) |
| memory_writer on people_unified | 50-75% | Any | Enrichment batch processing (NORMAL) |

**Key insight from Sep 18**: Load average of 25-30 with 92 chrome/kilo processes is expected on K11-Alpha during active browser sessions. Postgres writers at 50-75% concurrent are enrichment pipeline, NOT crisis.

## Verification (before assuming crisis)

```sql
SELECT pid, usename, application_name, state, now() - query_start AS duration, LEFT(query, 80) 
FROM pg_stat_activity 
WHERE datname IN ('ecosystem_central', 'people_unified', 'successbrian') 
ORDER BY duration DESC LIMIT 10;
```

## Rule
- Postgres PIDs with batched start times (within 5 min of each other) = scheduled batch, NOT runaway
- If `pg_stat_activity` shows all queries <30s duration AND agents healthy → load is Chrome/browser-driven, ignore
- Escalate only if: single query running >10min AND agent outbox also stale (both symptoms together)
