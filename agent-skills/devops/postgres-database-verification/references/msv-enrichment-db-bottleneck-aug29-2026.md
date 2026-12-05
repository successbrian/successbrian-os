# Session 2026-08-29: MSV Enrichment Database Write Bottleneck

## Context
- MSV enrichment running at 1,333 task completions/hr (12 workers, parallel BATCH=8)
- Database writes to `people.people` only ~20/min (1,200/hr) — below completion rate
- 210M live tuples, 4.9M dead tuples in `people.people`

## Issues Found

### 1. Long-Running Transaction Blocking Index
**PID 55425** — running 3+ hours:
```sql
INSERT INTO people.pipelines
    (person_id, pipeline, status, city, state, lead_score, entry_method, notes, date_entered, created_at)
SELECT p.id, 'oliabo_chicago', 'suspect', p.city, p.state,
       GREATEST(COALESCE(p.lead_score, 50), 50),
       'orphan_reconciliation_20260829',
       '{"orphan_reconciled": true, "cycle": "2026-08-29 04:07 UTC"}'::jsonb,
       NOW(), NOW()
FROM people.people p
WHERE p.state = 'CA'
```

**Locks held:** AccessShareLock on `idx_people_msv_date_notnull` (partial index on `msv_date WHERE msv_date IS NOT NULL`)
**Impact:** Blocks UPDATEs to `people.people` that set `msv_date` — our scrapers' primary write path.

**Fix:**
```sql
SELECT pg_terminate_backend(55425);
```

### 2. Database Bloat
| Metric | Value |
|--------|-------|
| Live tuples | 210,160,826 |
| Dead tuples | 4,919,365 |
| Last VACUUM | 2026-08-28 02:08 |
| Last autovacuum | 2026-08-25 00:42 |

**Problem:** Default `autovacuum_vacuum_scale_factor = 0.2` → 41M dead tuple trigger (never fires).
**Fix:**
```sql
VACUUM ANALYZE people.people;

-- Then tune autovacuum:
ALTER TABLE people.people SET (
    autovacuum_vacuum_scale_factor = 0.005,
    autovacuum_vacuum_threshold = 5000,
    autovacuum_vacuum_cost_limit = 2000,
    autovacuum_vacuum_cost_delay = 2
);
```

### 3. Write Throughput Mismatch
| Source | Rate |
|--------|------|
| Task completions | 1,333/hr |
| People.people updates | ~1,200/hr (20/min) |
| Gap | ~133/hr backlog |

**Root cause:** Each scraper does 1 UPDATE per record (8 per batch), not batched. Lock contention from long transaction + bloat slows individual UPDATEs.

### 4. Confusing msv_result States
| msv_result | People count (60 min) |
|------------|----------------------|
| found | 2 |
| verified | 62 |
| not_found | 539 |
| NULL | 427 |

**Problem:** 427 records have `msv_date` set but `msv_result=NULL` — other processes writing `msv_date` without result.

## Recommended Scraper Patch

**Batch UPDATEs per cycle (8 records):**
```python
# In _update_msv_results - collect batch, single commit
updates = []
for rec in records:
    updates.append((enrichment, record_id))
# Single executemany or multi-row UPDATE
cur.executemany("""
    UPDATE people.people
    SET msv_result = 'found',
        extra_data = COALESCE(extra_data, '{}'::jsonb) || %s::jsonb,
        msv_date = NOW()
    WHERE id = %s
""", updates)
conn.commit()
```

## Commands to Run

```bash
# 1. Kill blocking transaction
psql -h 100.118.53.47 -U memory_writer -d people_unified \
  -c "SELECT pg_terminate_backend(55425);"

# 2. Vacuum and analyze
psql -h 100.118.53.47 -U memory_writer -d people_unified \
  -c "VACUUM ANALYZE people.people;"

# 3. Tune autovacuum
psql -h 100.118.53.47 -U memory_writer -d people_unified \
  -c "ALTER TABLE people.people SET (autovacuum_vacuum_scale_factor = 0.005, autovacuum_vacuum_threshold = 5000);"

# 4. Verify
psql -h 100.118.53.47 -U memory_writer -d people_unified \
  -c "SELECT schemaname, relname, n_live_tup, n_dead_tup, last_vacuum, last_autovacuum FROM pg_stat_user_tables WHERE relname = 'people';"
```

## Expected After Fix
- Write throughput: 1,333/hr (matching task completions)
- No lock contention on `idx_people_msv_date_notnull`
- Autovacuum keeps dead tuples < 50K continuously