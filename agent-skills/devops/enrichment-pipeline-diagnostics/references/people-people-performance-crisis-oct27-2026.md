# people.people Performance Crisis — Oct 27 2026

## The Problem

`people.people` in `people_unified` database is **211,333,467 rows** with NO index on `enrichment_state`. Every query using `WHERE enrichment_state = 'none'` (or any value) **times out at 300s** because PostgreSQL must sequential scan the entire 211M-row table, even with `LIMIT 50`.

## Current State (Oct 27 2026)

| Enrichment State | Count | % of Total |
|-----------------|-------|------------|
| NULL (none set) | 209,344,553 | 99.1% |
| none | 1,630,653 | 0.77% |
| full | 152,380 | 0.07% |
| email_only | 128,715 | 0.06% |
| msv_only | 65,923 | 0.03% |
| partial | 11,243 | 0.005% |
| **TOTAL** | **211,333,467** | **100%** |

## Key Findings

- 1,427,353 of 1,630,653 'none' records have NO occupation (87.5%)
- 0 of 1,630,653 'none' records have email or phone
- Top 'none' state sources: address_reclaim (824K), people_discovery_swarm (469K), fec_donor_2010 (126K)
- 203,300 'none' records have occupation but missing email
- 861,217 'none' records have city+state but no occupation
- V4Pro balance: -$0.07 (unavailable), must use Ollama qwen2.5:7b

## Required Fix

```sql
CREATE INDEX idx_people_enrichment_state 
ON people.people (enrichment_state) 
WHERE enrichment_state IS NOT NULL 
  AND enrichment_state != '' 
  AND enrichment_state != 'None';
```

This partial index would cover all ~295K enriched records and make queries feasible.

## Impact

- Every enrichment heartbeat returns 0 records enriched
- VACUUM ANALYZE completes but doesn't help (no index)
- Simple COUNT(*) FROM people.people works (returns 211M in ~70s)
- But any WHERE clause with enrichment_state times out at 300s
- This is a **systemic blocker** for ALL enrichment work

## Sources

- Live psql queries on people_unified.people.people, Oct 27 2026
- VACUUM ANALYZE ran successfully (no errors)
- No existing index on enrichment_state (verified via pg_indexes)
