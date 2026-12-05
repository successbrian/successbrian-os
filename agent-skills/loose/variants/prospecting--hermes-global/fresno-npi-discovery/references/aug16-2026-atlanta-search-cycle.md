# Aug 16, 2026 — Atlanta Search Cycle for Fresno Metro

## Cycle Summary
Post-event cycle for Dream Big Fresno (Aug 15, 2026). Atlanta scout operated the cycle targeting Fresno metro with `source='atlanta_search'` and `pipeline='oliabo_atlanta'`.

## What Ran
- **NPI Registry API** — 6 cities × 7 taxonomies (chiropractor, nutritionist, dietitian, massage therapist, physical therapist, physician, nurse practitioner)
- **Batch insert pattern** — temp-table `_npi_candidates` loaded via `\copy`, then `INSERT…SELECT NOT EXISTS` for dedup
- **Pipeline linking** — new NPI records linked to `people.pipelines` (`pipeline='oliabo_atlanta'`, `status='suspect'`)
- **Existing lead linking** — 25,047 existing `atlanta_search` records linked to `oliabo_atlanta` pipeline
- **Reporting** — `lead_scraper.agent_reports` + A2A hub (`altair`, `meghan-alpha`)

## Verified Metrics
| Metric | Count |
|--------|-------|
| New NPI providers inserted | 693 |
| NPI providers fetched | 1,123 |
| Existing leads linked to `oliabo_atlanta` | 25,047 |
| Final `atlanta_search` in `oliabo_atlanta` | 26,032 |
| Wellness/MLM/Coach/Consultant (CA) | 631 |

### City Breakdown
- Fresno: 12,417
- Clovis: 3,440
- Madera: 1,974
- Visalia: 4,156
- Tulare: 1,066
- Hanford: 1,671

## Key Learnings

1. **Batch insert pattern is essential** — temp table + COPY + INSERT…SELECT is ~100x faster than per-row inserts
2. **created_date must be explicit** — `people.people.created_date` has no DEFAULT NOW(); omit it and you cannot identify new rows by age
3. **execute_code blocked in cron** — must use write_file + terminal pattern
4. **A2A hub works** from cron mode when called via urllib in a file-based script
5. **SearXNG/browser blocked** — only NPI + existing DB linking viable this cycle

## Pipeline State Post-Cycle
- Total `oliabo_atlanta` pipeline: 52,838
- `atlanta_search` source in pipeline: 26,032
- Event: Dream Big Fresno (Aug 15, 2026) — completed
