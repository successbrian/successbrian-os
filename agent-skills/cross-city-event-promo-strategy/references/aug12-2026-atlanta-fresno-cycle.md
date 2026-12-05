# Aug 12, 2026 — Atlanta Scout Fresno Cycle Execution

## Summary
Atlanta scout (`oliabo-atlanta`) ran a cross-city discovery cycle for Dream Big Fresno (Aug 15, 2026). Inserted 80 new leads into `people_unified.people` with `source='atlanta_search'`, `pipeline='oliabo_atlanta'`.

## Pipeline State After Cycle
| Metric | Value |
|--------|-------|
| Total oliabo_atlanta | 23,956 |
| CA-only | 23,937 |
| Fresno metro (75-mi) | 22,561 |
| Wellness | 855 |
| MLM | 13 |

## Discovery Sources
| Source | New Leads | Notes |
|--------|-----------|-------|
| NPI Registry API | 66 | 18 wellness taxonomies × 6 cities (Fresno, Clovis, Madera, Visalia, Tulare, Hanford). Mostly duplicates (pipeline mature), but fresh inserts still flow. |
| SearXNG | 14 | 10 queries → blog/business pages → name extraction. Most were duplicates; 14 new. |
| Bing RSS | 0 | LinkedIn-focused queries returned no extractable person names. |

## Key Technical Details
- **Database**: `people_unified.people` + `people.pipelines` + `people.phones`
- **Auth**: `successbrian` role via Unix socket (no password needed)
- **Insert pattern**: Simplified — only `first_name, last_name, source, city, state, lead_score, occupation` on `people.people`; pipeline link with `status='suspect'`
- **Dedup**: Case-insensitive check on `first_name + last_name + LOWER(city)` before insert
- **Phone**: Inserted into `people.phones` with `phone_type='location'` for NPI addresses

## Maturity Assessment
- NPI discovery is mature for Fresno metro (high duplicate rate), but NOT fully exhausted
- SearXNG→direct site visit pipeline still yields new leads (14 from 10 queries)
- Bing RSS: not viable for person-level leads in this territory
- **Verdict**: Continue hybrid NPI + SearXNG; do not pivot to enrichment yet

## A2A Reporting
- Reports sent to `altair` and `meghan-alpha` via `message/send` with `from`, `to`, `message` params
- Cycle report inserted into `ecosystem_central.lead_scraper.agent_reports`
