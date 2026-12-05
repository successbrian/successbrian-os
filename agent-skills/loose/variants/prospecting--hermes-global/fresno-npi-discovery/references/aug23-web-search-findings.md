# Aug 23, 2026 — web_search TOOL Findings

## What Works
- `web_search` TOOL (DuckDuckGo backend) works in cron mode — native Hermes tool, bypasses Tirith
- Returns URLs + snippets with phone numbers and business names
- Best query patterns: `"Fresno California yoga studio owner instructor contact"` (returned local iBegin + LinkedIn results)
- Direct business page visits via `curl -sL --compressed -A "Mozilla/5.0"` — extract emails/phones/names from static HTML

## What's Blocked
- SearXNG: raw IP + HTTP blocked by Tirith
- Google: captcha in cron mode
- Bing: CSS-only responses
- Chamber directories: JS-rendered/blocked
- MLM locators (Arbonne, Norwex, doTERRA, Herbalife, Beachbody): JS-rendered/blocked
- LinkedIn: JS-rendered, no data via curl

## Verified Results (Aug 23)
| Source | Leads Found | Notes |
|--------|-------------|-------|
| Psychology Today Fresno | 8 new | 15 therapist names from 1.2MB directory HTML |
| Ashtanga Fresno | 1 | caden@ashtangafresno.com, 559-272-8972 |
| iBegin yoga/massage dirs | 0 | Phone numbers only, no person names/emails |
| Tatum's Training | 0 | Name in snippet but no contact info on page |
| MLM consultant searches | 0 | All non-local (Charlotte NC, Milwaukee WI, etc.) |

## Key Insight
On Aug 23, 423 total new leads were discovered (414 NPI + 8 Psychology Today + 1 web). NPI Registry API is the only high-yield source. Web search is supplementary (≤1 lead per cycle). For Fresno event prospecting, prioritize NPI discovery with extended taxonomies before attempting web search.