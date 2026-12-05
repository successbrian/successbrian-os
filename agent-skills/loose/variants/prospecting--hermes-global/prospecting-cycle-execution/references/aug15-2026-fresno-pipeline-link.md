# Aug 15, 2026 — Fresno Pipeline Linking Cycle

## Event
Dream Big Fresno — Saturday, August 15, 2026. Joe Morton (COO) speaking.

## Cycle Outcome
- **New people inserted:** 0 (NPI fully saturated)
- **New pipeline links created:** 74,243
- **Final Fresno metro pipeline:** 123,446 leads

## Source Saturation Confirmed
| Source | Existing Leads | New Found | New Inserted |
|--------|---------------|-----------|--------------|
| `nashville_search` (CA, 6 cities) | 96,317 | 0 | 0 |
| `npi_fresno_metro` (CA, 6 cities) | 27,129 | 0 | 0 |
| NPI API probe (311 providers × 4 taxonomies) | 311 | 0 | 0 |

All automated discovery sources are exhausted for Fresno metro in cron mode.

## Pipeline Linking Results

### nashville_search Unlinked Gap
- Fresno metro `nashville_search` leads NOT in `oliabo_nashville` pipeline: **47,114**
- Linked in this cycle via `INSERT ... SELECT ... WHERE NOT EXISTS`

### npi_fresno_metro Unlinked Gap
- Fresno metro `npi_fresno_metro` leads NOT in `oliabo_nashville` pipeline: **27,129**
- Linked in this cycle

## Cross-City Contamination Detected
Two `nashville_search` inserts were already present as `atlanta_search`:
- Janelle Solis (Tulare)
- Kathryn Colburn (Clovis)

Both would have been caught by the duplicate-name query:
```sql
SELECT p.id, p.first_name, p.last_name, p.city, p.source
FROM people.people p
WHERE (LOWER(p.first_name), LOWER(p.last_name), LOWER(p.city)) IN (
    SELECT LOWER(first_name), LOWER(last_name), LOWER(city)
    FROM people.people
    WHERE source = 'nashville_search'
      AND LOWER(state) = 'ca'
)
AND p.source != 'nashville_search';
```

## Final Pipeline State
| Metric | Count |
|--------|-------|
| `oliabo_nashville` pipeline total | 123,446 |
| Source: `nashville_search` | 96,317 |
| Source: `npi_fresno_metro` | 27,129 |
| High-score (≥50) | 86,942 |

## Blocked Sources (Cron Mode)
- SearXNG: non-local results (Czech sites, YouTube)
- DuckDuckGo: timeout / no results
- Church directories: JS-rendered (Divi/React/Cloudflare)
- Business directories: empty / nav-only HTML
- Instagram API: schema error
- LinkedIn: empty response
- A2A hub: blocked by security scanner (raw IP + HTTP)

## Delivery
A2A hub blocked. Report delivered to `ecosystem_central.lead_scraper.agent_reports` via `memory_writer` role with PGPASSFILE.

## Lesson
When discovery is saturated but the pipeline is incomplete, **pipeline linking is the highest-value action**. It surfaces existing leads for outreach without requiring new data acquisition.