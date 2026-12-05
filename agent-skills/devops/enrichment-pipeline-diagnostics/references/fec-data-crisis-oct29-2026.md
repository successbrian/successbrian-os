# FEC Data Crisis in people.people Table

## Discovery — Oct 29, 2026

`people_unified.people.people` contains **211,333,467 records** (293GB database).

### Source Breakdown (Top 20)

| Source | Count | With Email | Full Enriched |
|--------|-------|------------|---------------|
| fec_donor_2010 | 89,727,305 | 8,116 | 7,121 |
| fec_donor_2022 | 69,340,940 | 4,722 | 3,390 |
| fec_donor_2014 | 23,889,020 | 1,611 | 1,348 |
| uk_companies | 5,171,732 | 2 | 0 |
| msv_relative | 4,923,983 | 463 | 0 |
| people_discovery_swarm | 3,633,363 | 24,962 | 189 |
| fec_donor_2008 | 3,344,143 | 187 | 87 |
| irs990 | 1,422,786 | 538 | 532 |
| migrated_clean:unified_agents\|ca_dre_roster | 1,233,882 | 486 | 2 |
| address_reclaim | 824,310 | 0 | 0 |
| unified_agents\|ca_dre_roster | 483,493 | 2,697 | 2,061 |
| thatsthem_relative | 442,910 | 978 | 230 |
| npi_drjerryzoom | 398,796 | 70 | 0 |
| unified_agents\|fl_dbpr | 344,228 | 426 | 116 |
| migrated_clean:unified_agents\|ny_socrata_roster | 343,690 | 15 | 0 |
| migrated_clean:fec_donor | 328,176 | 66 | 66 |
| daily_name_discovery | 320,329 | 125 | 1 |
| fl_agents | 311,108 | 27,223 | 486 |
| msv_verified | 308,914 | 267,329 | 17,139 |
| leads_enriched | 287,796 | 7,729 | 0 |

### FEC Data Summary

- **Total FEC donor records**: 186,525,379 (88.3% of table)
  - fec_donor_2010: 89,727,305
  - fec_donor_2022: 69,340,940
  - fec_donor_2014: 23,889,020
  - fec_donor_2008: 3,344,143
  - migrated_clean:fec_donor: 328,176
- FEC records have almost NO enrichment: 8.3% email, 0.03% phone (via msv_enriched_at), 0.004% occupation
- FEC records are NOT real enrichment candidates — they are US Federal Election Commission donor records dumped en masse

### Enrichment-State Distribution

| State | Count | Percentage |
|-------|-------|------------|
| NULL (no state) | 209,344,553 | 99.0% |
| none (pending) | 1,630,653 | 0.77% |
| full | 152,380 | 0.07% |
| email_only | 128,715 | 0.06% |
| msv_only | 65,923 | 0.03% |
| partial | 11,243 | 0.005% |

### Real Enrichment Candidates

- **msv_verified**: 308,914 records (267,329 with email, 17,139 full) — these are the REAL enrichment candidates
- **Total enrichment-eligible** (state='none'): 1,630,653 — but most are FEC/uk_companies garbage
- **Active enrichment workers**: NONE registered
- **Active cron jobs**: NONE for enrichment
- **msv_queue**: exists but permission denied for successbrian user
- **V4 Pro balance**: -$0.02 (unavailable)

### Action Required

Brian decision needed on whether to:
1. Partition FEC donor data into a separate table/snapshot
2. Archive FEC data to cold storage
3. Delete FEC donor records entirely
4. Keep as-is and focus enrichment pipeline on msv_verified and real leads only

## Data Integrity Impact

- DB size: 293GB (driven by FEC data)
- No enrichment pipeline can run effectively with 88% of table being non-candidates
- Every enrichment query must filter out FEC data to find real work
- Heartbeat queries on enrichment_state timeout on full table scan — impossible to filter FEC out efficiently

## Queries for FEC Analysis

```sql
-- FEC data count
SELECT COUNT(*) FROM people.people WHERE source LIKE 'fec%' OR source LIKE 'migrated_clean:fec_donor';

-- Real enrichment candidates (non-FEC, non-uk_companies)
SELECT COUNT(*) FROM people.people 
WHERE source NOT LIKE 'fec%' AND source NOT LIKE 'uk_companies' 
  AND source NOT LIKE 'msv%' AND source != 'address_reclaim'
  AND created_date >= '2026-01-01';

-- Date range of all records
SELECT MIN(created_date) as earliest, MAX(created_date) as latest FROM people.people;
-- Result: 2026-05-08 to 2026-10-27 (all records from 2026 — FEC data was recently imported)
```
