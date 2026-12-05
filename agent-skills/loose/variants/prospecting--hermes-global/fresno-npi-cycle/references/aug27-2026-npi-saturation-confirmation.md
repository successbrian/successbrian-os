# Aug 27, 2026 — NPI Saturation Confirmation (Oliabo Atlanta Search Cycle)

## Overview
Date: Aug 27, 2026 | Agent: oliabo-fresno | Pipeline: oliabo_atlanta | Event: Dream Big Fresno (Aug 15, 2026)
Source: atlanta_search | Territory: Fresno, Clovis, Madera, Visalia, Tulare, Hanford (75-mile radius)

## Cycle Results

| Metric | Value |
|--------|-------|
| Pipeline before | 833,571 |
| Pipeline after | 833,634 |
| **Delta (orphan reconciliation)** | **+63** |
| NPI providers fetched | 2,821 |
| NPI queries (6 cities × 20 taxonomies) | 120 |
| New leads inserted | 0 |
| Duplicate rate | **100%** |
| A2A reports delivered | altair ✅, meghan-alpha ✅ |
| agent_reports logged | ecosystem_central ✅ |

## Key Finding: Full NPI Saturation Confirmed

The Aug 22 analysis showed 100% dup rate across 10 specialty subspecialty queries (Cycle 4). Today's cycle confirms saturation across the **full wellness taxonomy sweep** (20 taxonomies × 6 primary cities = 120 API calls):

- 2,821 providers fetched
- 0 net-new leads after SQL-level dedup (NPI + name+city)
- All providers already exist in `people.people` with `extra_data->>'npi'`

**Conclusion:** NPI Registry API is exhausted for Fresno metro wellness providers. No further NPI cycles will yield new leads.

## Orphan Reconciliation: Highest-Yield Pivot

With NPI saturated, the orphan reconciliation query added **63 leads** — existing `atlanta_search` records in `people.people` (from prior web scraping, blog discovery, obituary survivors, etc.) that were not yet linked to the `oliabo_atlanta` pipeline.

```sql
INSERT INTO people.pipelines (person_id, pipeline, status, lead_score, city, state, country, entry_method, date_entered, created_at, updated_at)
SELECT p.id, 'oliabo_atlanta', 'suspect', GREATEST(COALESCE(p.lead_score, 50), 50),
       p.city, p.state, 'US', 'orphan_reconciliation_aug27', NOW(), NOW(), NOW()
FROM people.people p
WHERE p.source = 'atlanta_search'
  AND p.state = 'CA'
  AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford')
  AND NOT EXISTS (SELECT 1 FROM people.pipelines pl WHERE pl.person_id = p.id AND pl.pipeline = 'oliabo_atlanta')
ON CONFLICT DO NOTHING;
```

## Pipeline City Breakdown (100+ cities in 75-mile radius)

| City | Count |
|------|-------|
| fresno | 426,737 |
| visalia | 107,974 |
| clovis | 98,553 |
| madera | 48,546 |
| hanford | 37,352 |
| tulare | 31,265 |
| porterville | 17,624 |
| sanger | 9,419 |
| exeter | 7,172 |
| kingsburg | 6,456 |
| ... + 90 more cities | ... |

## Working Script Template (Aug 27)

Key improvements over prior templates:
1. **ThreadPoolExecutor** for parallel NPI queries (4 workers, ~41s vs 322s sequential)
2. **SQL-level dedup** in INSERT statement (no pre-loading existing NPIs/names)
3. **Extended psql timeouts** (60-180s) for complex queries on large tables
4. **Tirith-safe execution**: write_file → terminal("python3 /tmp/...") pattern
5. **A2A `from` parameter** (not `sender`) per hub v3.0.0 requirement

See `scripts/fresno-npi-atlas-search-aug27.py` for the complete script.

## Next Steps

1. **Stop NPI cycles** for Fresno metro — source exhausted
2. **Pivot to enrichment** — Meghan's people-scout pipeline for name-only leads
3. **Web discovery** — Targeted `web_search` for MLM consultants, affiliate bloggers, wellness professionals (see `fresno-web-curl-lead-discovery` skill)
4. **Church/school directories** — Static HTML sources for real person emails
5. **Obituary survivors** — Legacy.com guestbook API / Frazer CMS sitemaps for living contacts