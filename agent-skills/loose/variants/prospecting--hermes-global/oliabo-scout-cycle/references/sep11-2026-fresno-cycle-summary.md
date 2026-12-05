# 2026-09-11 Fresno Cycle Summary

**Event:** Dream Big Fresno (Aug 15, 2026)
**Scout Cycle:** oliabo-nashville

## Pipeline State
- **oliabo_nashville pipeline:** 848,138 total leads
- **CA leads (target state):** 848,138 (100% contamination, no OOS leads)
- **nashville_search source:** 123,893 leads across 6 Fresno metro cities
  - Fresno: 50,715 | Visalia: 15,715 | Clovis: 9,788 | Madera: 9,255 | Hanford: 6,161 | Tulare: 4,307
- **Email coverage:** 2,697 leads (2.2%) out of 123,893 — phone-only leads dominate

## Orphan Reconciliation
- **Unlinked people.people records:** 740,204 (CA + 6 cities, all sources)
- **Successfully linked to oliabo_nashville:** 934 leads
- **Batch pattern:** LEFT JOIN IS NULL + LIMIT 200/city (Pattern B), 8×200 = 1,600 links primary + remaining via geometric subtraction
- **Key query pattern:**
  ```sql
  INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score, entry_method, notes, date_entered, created_at)
  SELECT p.id, 'oliabo_nashville', 'suspect', LOWER(p.city), p.state, GREATEST(COALESCE(p.lead_score, 0), 50),
         'orphan_reconciliation_nashville_cycle', '{"orphan_reconciled": true}', NOW(), NOW()
  FROM people.people p
  LEFT JOIN people.pipelines pl ON pl.person_id = p.id AND pl.pipeline = 'oliabo_nashville'
  WHERE p.state = 'CA' AND LOWER(p.city) IN ('fresno','clovis','madera','visalia','tulare','hanford') AND pl.id IS NULL
  LIMIT 200;
  ```

## Web Discovery
- **SearXNG:** Returns non-local results for Fresno queries (Czech sites, Wikipedia, city pages, TripAdvisor) — 0 actionable leads
- **Wellness.com:** Blocked/JS-rendered, no person-level data
- **Meetup.com:** Event data only, no contact info
- **Craigslist:** HTTP 429 blocked
- **Conclusion:** Supplementary sources unreliable for Fresno metro in cron mode

## Key Findings & Actions
1. **Pipeline saturation confirmed:** nashville_search already covers all 6 Fresno metro cities with 123,893 leads — 100% mature
2. **Orphan reconciliation productive:** 934 unlinked leads linked in batches of 200/city
3. **Web discovery unrewarding:** All search engines blocked or returned generic/non-local results
4. **Next steps:** Shift from discovery to enrichment of existing 123,893 nashville_search leads (phone-only, no emails)
5. **A2A report:** Sent via `message/send` with `from` parameter to `altair`; also INSERTed into `lead_scraper.agent_reports` via `memory_writer` role

## References
- people-unified-pipeline-patterns/SKILL.md — safe insert/convention reference
- oliabo-scout-cycle/SKILL.md — full A2A/db/dedup patterns
- npi-field-mapping.md — NPI API curl workaround and field names
- database-permissions.md — two-database auth model (people_unified vs ecosystem_central)