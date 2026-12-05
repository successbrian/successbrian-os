# Aug 17, 2026 — Cron-Mode Source Status Update

## Verified Blocked Sources (Aug 17, 2026)

These sources were confirmed blocked or non-functional during the Aug 17 Atlanta→Fresno search cycle:

| Source | Outcome | Notes |
|--------|---------|-------|
| SearXNG (`100.118.196.66:8888`) | Generic/non-local results | Czech sites, YouTube, TikTok for Fresno queries |
| DuckDuckGo (`web_search`) | Timeout / "No results found" | Useless for city-specific wellness lead discovery |
| Arbonne consultant dir | JS-rendered / blocked | `myarbonne.com` subdomains return empty or shell HTML |
| Beachbody coach dir | JS-rendered / blocked | `teambeachbody.com/coaches` returns empty |
| doTERRA wellness advocate dir | JS-rendered / blocked | `mydoterra.com` returns empty |
| Manta business dir | Empty / nav-only | `/us/ca/fresno/yoga-studios/` returns 0 matches |
| Yellow Pages search | Empty | `search?search_terms=wellness&geo_location_terms=fresno` returns 0 |
| Eventbrite Fresno wellness | Nav links only | No event/attendee data extractable |
| Instagram API | Schema error | `laser.provider/ig_business_category_subvertical has been deleted` |
| LinkedIn curl | Empty | JS-rendered, no person data in initial HTML |
| Fresno Chamber dir | Empty | `fresnochamber.com/directory/` returns 1 line |
| Google curl | Captcha / empty | Returns empty or blocked in cron mode |
| Church staff dirs | Connection timeouts | JS-rendered in cron mode |
| Bing RSS | Generic results | Returns only generic city/tourism pages |

## Working Sources

| Source | Status | Notes |
|--------|--------|-------|
| NPI Registry API | ✅ Working | Names + phones only, no emails. Use curl via subprocess. |
| people_unified pipeline queries | ✅ Working | Direct psql via Unix socket |
| ecosystem_central agent_reports | ✅ Working | Primary delivery mechanism (A2A hub blocked) |

## A2A Hub Block — Specifics (Aug 17, 2026)

When the A2A hub is accessed from cron mode via raw IP HTTP, the `/api/rpc` endpoint returns SearXNG HTML shell instead of JSON-RPC. This means `message/send` and all RPC calls **fail silently** — no HTTP error, just wrong content type.

**Working delivery alternative:** `lead_scraper.agent_reports` INSERT via `memory_writer` role.
