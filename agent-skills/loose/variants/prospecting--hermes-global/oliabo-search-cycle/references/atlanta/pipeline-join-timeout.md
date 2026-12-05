# Pipeline JOIN Timeouts at Scale — Atlanta Scout

## Context

As of Jul 11, 2026, the `people.pipelines` table has grown to **406,626 rows** for `oliabo_atlanta` (delta: +7 from Jul 10). At this scale, complex JOIN queries that worked at 40K rows consistently time out. The table lacks a composite index on `(pipeline, status, person_id)`, causing full table scans on every JOIN and INSERT.

## Which Queries Work vs. Time Out (at 406K rows)

| Query Pattern | Timeout | Notes |
|--------------|---------|-------|
| `SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';` | ✅ Instant (<1s) | Simple count by pipeline name |
| `SELECT status, COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta' GROUP BY status;` | ✅ Instant | Single-table GROUP BY works fine at 406K |
| `SELECT id, event_name, event_date, city, state, venue, is_active FROM people.events WHERE pipeline = 'oliabo_atlanta' ORDER BY event_date;` | ✅ Instant | events table is small (14 rows) |
| `SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id = p.id WHERE pl.pipeline = 'x';` | ⚠️ 20s+ borderline | JOIN on person_id without index — slow but may complete |
| `SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id = p.id WHERE pl.pipeline = 'x';` | ⚠️ 20s+ borderline | JOIN on person_id without index — slow but may complete |
| `SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON ... AND EXISTS (SELECT 1 FROM people.emails e WHERE e.person_id = p.id ...);` | ✅ ~8-10s | EXISTS subquery is _much_ faster than LEFT JOIN for email checks |
| `SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON ... AND p.msv_date IS NOT NULL;` | ❌ 30s+ timeout | MSV enrichment scan on 406K rows |
| `SELECT COUNT(*) ... COUNT(*) FILTER (WHERE p.lead_score >= 90) ... ROUND(AVG(p.lead_score),1) ...` | ❌ 60s timeout | Multi-aggregate JOIN scan — worst offender |
| `SELECT source, COUNT(*) ... GROUP BY source ORDER BY cnt DESC` | ❌ 60s timeout | GROUP BY on 406K JOIN |
| `SELECT ... FROM people.email_tracking et JOIN people.pipelines pl ON pl.person_id = et.person_id ...` | ✅ ~2-3s | email_tracking has fewer rows than pipelines; JOIN is fast |
| `SELECT ... FROM people.events WHERE pipeline = 'oliabo_atlanta' ...` | ✅ Instant | events table is small |

## Fallback Approach (When the Cycle Script Crashes Mid-Query)

The `a2a-cycle.py` script's `pg()` function uses `subprocess.run` with a 30s timeout on every query. If any query times out, the script raises `TimeoutExpired` and exits — all subsequent data collection is lost. When this happens:

1. **Get the baseline count first** — it always works:
   ```sql
   SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
   ```

2. **Run individual leaner queries** — one at a time, with shorter timeouts per query:
   ```bash
   # Email count using EXISTS (fastest pattern):
   SELECT COUNT(*) FROM people.people p
   JOIN people.pipelines pl ON pl.person_id = p.id
   WHERE pl.pipeline = 'oliabo_atlanta' AND pl.status IN ('suspect','prospect')
   AND EXISTS (SELECT 1 FROM people.emails e WHERE e.person_id = p.id AND e.email != '');

   # Email tracking counts (always fast — small table):
   SELECT COUNT(*) FROM people.email_tracking et
   JOIN people.pipelines pl ON pl.person_id = et.person_id
   WHERE pl.pipeline = 'oliabo_atlanta' AND et.event_type = 'sent';
   # Same pattern for 'open', 'reply'

   # Events (always fast — small table):
   SELECT id, event_name, event_date, city, state, is_active
   FROM people.events WHERE pipeline = 'oliabo_atlanta' ORDER BY event_date;
   ```

3. **Accept partial results** — If MSV, score tiers, or top sources time out, log it and continue with the data you have. A report with partial data is better than no report. The orchestrator (`meghan-alpha`) needs to know:
   - Total pipeline count
   - Delta from prior cycle
   - Email coverage count
   - Email engagement metrics
   - Events discovered
   - Which queries failed (with timeout duration)

4. **State file update** — Even if the script crashes, manually update `.pipeline_state.json` so the next cycle has an accurate prior count:
   ```json
   {"pipeline_total": 406619, "cycle_tag": "2026-07-10T1832TUTC",
    "timestamp": "2026-07-10 18:32 UTC", "consecutive_zero": 4}
   ```

## Root Cause

The `people.pipelines` table has no composite index on `(pipeline, status, person_id)`. At 406K rows:
- Every INSERT requires a full table scan for the `ON CONFLICT` check
- Every JOIN on `person_id` lacks a covering index for the pipeline-filtered subset
- Aggregation queries (COUNT with FILTER, GROUP BY, AVG) scan the full JOIN result set

**Recommended fix:**
```sql
CREATE INDEX CONCURRENTLY idx_pipelines_pipeline_status_person
ON people.pipelines (pipeline, status, person_id);
```

This index would:
- Make INSERTs instant (unique check on indexed columns)
- Make pipeline-filtered JOIN queries use index scan instead of seq scan
- Enable index-only scans for COUNT queries

## Queries That Could Be Simplified to Avoid JOINs Entirely

Until the index is added, some stats can be derived from simplified queries:

| Goal | Instead of JOIN | Use this (on people.pipelines only) |
|------|----------------|-------------------------------------|
| Total count | `SELECT COUNT(*) FROM people.people p JOIN ...` | `SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';` |
| Status breakdown | Multi-JOIN with FILTER | `SELECT status, COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta' GROUP BY status;` |
