# Aug 10, 2026 — Nashville→Fresno NPI Cycle: Pipeline Saturation & Dedup Lessons

## Cycle Summary
- Agent: `oliabo-nashville` running Fresno metro NPI discovery
- Event: Dream Big Fresno, Aug 15, 2026
- Cities: Fresno, Clovis, Madera, Visalia, Tulare, Hanford + 20 extended
- Taxonomies: 16 healthcare types
- NPI API result: 8,839 providers checked, 8,133 unique after in-memory dedup

## Database State at Cycle End
| Metric | Count |
|--------|-------|
| `nashville_search` people total | 84,702 |
| Linked to `oliabo_nashville` | 67,046 |
| Total `oliabo_nashville` pipeline entries | 108,132 |
| True unique new leads this cycle | 1–4 |

## Key Finding: Pipeline Saturation
The `oliabo_nashville` pipeline already contained **107,295+ existing `nashville_search` leads** before this cycle ran. The NPI Registry's Fresno metro healthcare pool is effectively exhausted for this source tag. Almost every provider returned by the API this cycle already existed in the database.

## Issues Encountered

### 1. Dedup Pre-Load Timeout
The original cycle script used `LOWER(p.source)` in the dedup pre-load query. On the 200M+ row `people.people` table, this triggers a full table scan and times out. The pre-load returned 0 existing names, causing massive duplicate insertion.

**Fix:** Use exact source match: `p.source = 'nashville_search'` (indexed, instant).

### 2. Aggressive Post-Cycle Dedup
Cleanup scripts using a 20-minute time window and correlated subqueries deleted ~40,000 pipeline entries (including valid existing records) before being stopped. FK constraint violations occurred when deleting people before phones/pipelines.

**Fix:** Fix the pre-load query instead. Never run broad post-cycle dedup on `people.people` without dependency-order cleanup.

### 3. Pipeline Duplicate Accumulation
`people.pipelines` has no unique constraint on `(person_id, pipeline)`. Duplicate pipeline entries accumulate across cycles. This cycle cleaned up 45,611 duplicate pipeline rows for `oliabo_nashville`.

### 4. Phone Insert Timeout
Large `VALUES` clauses for `people.phones` joined back to `people.people` exceeded psql's 30s timeout. Deferred to next cycle with smaller batches.

## Corrected Cycle Script
Updated script saved to `/tmp/nashville-fresno-cycle-fixed-1786410122.py` with:
- Exact-source-match dedup pre-load
- Proper `from` param for A2A `message/send`
- Full 31-column `people.people` INSERT
- Chunk size 50 for reliable full-column inserts

## A2A Report
Corrected cycle report delivered to `altair` and `meghan-alpha` via hub `message/send`.

## Recommendation
Future NPI cycles should check pipeline saturation first. If the pipeline already holds 50K+ leads from the same source tag, skip the cycle or switch to a new vertical/source rather than re-hitting the same NPI pool.
