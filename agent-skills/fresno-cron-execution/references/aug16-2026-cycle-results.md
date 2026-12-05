# Aug 16, 2026 Cycle Results — Dream Big Fresno

## Event
Dream Big Fresno — Saturday, August 15, 2026. Joe Morton (COO) speaking.

## Cycle Execution Summary
- **NPI Registry API:** Fully saturated. Sample: 6 queries (2 cities × 3 taxonomies), 426 existing, **0 new**.
- **Web discovery sources:** All blocked in cron mode (SearXNG, DuckDuckGo, directories JS-rendered).
- **Action taken:** Verified pipeline counts, attempted pipeline linking, delivered cycle report.
- **New people inserted:** 0
- **New pipeline links created:** 0

## Verified Pipeline Counts (Aug 16, 2026)

| Metric | Count |
|--------|-------|
| `oliabo_nashville` pipeline total | **123,454** |
| Fresno metro linked | **123,454** |
| `nashville_search` source | 96,318 |
| `npi_fresno_metro` source | 27,129 |
| `nashville_search_searxng` | 5 |
| `atlanta_search` | 2 |

## Pipeline Linking Result
- Attempted to link unlinked `nashville_search` CA Fresno metro leads to `oliabo_nashville` pipeline
- Result: **0 new links** — all existing leads already linked
- Bug encountered: `memory_writer` over Unix socket fails with `Peer authentication failed`
- Fix: Use TCP `-h 127.0.0.1` with PGPASSWORD env var

## Source Reliability (This Cycle)

| Source | Outcome | Notes |
|--------|---------|-------|
| NPI Registry API | ✅ Working but saturated | All providers already in DB |
| people_unified pipeline queries | ✅ Working | Unix socket for successbrian, TCP for memory_writer |
| ecosystem_central agent_reports | ✅ Working | Primary delivery mechanism |
| A2A hub | ✅ Reachable | `message/send` returned `sent: true` to altair |
| SearXNG | ❌ Blocked | Non-local results only |
| DuckDuckGo | ❌ Blocked | Timeout / no results |
| Web directories | ❌ Blocked | JS-rendered, empty, or Tirith-blocked |

## Report Delivery
- **Primary:** `lead_scraper.agent_reports` INSERT via `memory_writer` role ✅
- **Secondary:** A2A hub `message/send` to `altair` ✅ (hub is reachable from cron mode)

## Conclusion
`nashville_search` source is fully saturated for Fresno metro. No net-new leads available without a new source tag or non-cron web discovery. Pipeline remains viable at 123,454 leads for outreach.
