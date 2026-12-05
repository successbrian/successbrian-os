# Aug 23, 2026 — Web Discovery Session Findings

## NPI API — Full Saturation Confirmed (atlanta_search)

- **Query:** 21 edge taxonomies × 6 Fresno metro cities = 126 API calls
- **Providers fetched:** 2,077
- **Net-new inserts:** 0 (100% dup rate)
- **Existing NPI pre-loaded:** 15,619 from `people.people.extra_data->>'npi'`
- **Pipeline total:** 739,120 | Fresno metro: 738,135 | atlanta_search Fresno metro: 24,186
- **Conclusion:** NPI discovery is fully exhausted for atlanta_search. Pivot to web-based discovery.

## Web Search Sources Tested

### `web_search` TOOL (DuckDuckGo backend)
- **Status:** ⚠️ Works but limited
- **Per-turn limit:** 50 calls max (hard block after 50: `loop_web_search_cap`)
- **Query quality:** Heavy pollution with non-local results (Wikipedia pages for "Clovis I", city homepages, generic travel sites)
- **Yield:** Snippets provide name + title + location, but extracting full contact info requires separate curl
- **Pitfall:** Cannot import `hermes_tools` into terminal-executed Python — web_search must be called as a direct tool invocation, not from inside a `/tmp/` script

### Direct site visits via curl
Tested with: `curl -sL --compressed -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"`

| Site | Status | Result |
|------|--------|--------|
| bluemoonyogastudios.com/meet-the-team | ✅ Static HTML | 20+ team member names found via h2 headings, 1 role-based email (hello@bluemoonyogastudios.com) |
| faynutrition.com/about/ | ❌ 404 | Page not found |
| hokokianchiropractic.com/ | ❌ 404 on /about/ | Site appears down or restructured |
| painandinjurychiropractic.com | ❌ Empty | No content returned |
| healthprofs.com Fresno pages | ❌ JS-rendered | Only image filenames in content |
| zocdoc.com | ❌ JS-rendered | No practitioner names |
| yellowpages.com Fresno | ❌ Cloudflare | Challenge page returned |
| cylex.us.com | ❌ Cloudflare | "Attention Required" page |
| structureshealth.com | ❌ Empty | No content returned |
| findyourtrainer.com/fresno | ⚠️ Limited | Only generic email (contact@getfyt.com), no individual names |
| tatums-training.com | ❌ Wix JS | Full page is Wix-rendered, no staff names extracted |
| fresnochurch.com/our-team | ❌ 403 Forbidden | Access denied |
| Yelp pages | ❌ JS-rendered | No names or emails extracted |

### Business directories
All blocked or JS-rendered: Manta, Healthgrades, Yelp, Zocdoc, YellowPages, Craigslist (empty response).

## What Works in Cron Mode

1. **NPI Registry API** — free, no auth, returns JSON. But atlanta_search is fully saturated.
2. **web_search TOOL** — returns URL + snippet with names/titles/locations. Must be called as direct tool, not from Python script.
3. **curl on static HTML** — works when page serves clean HTML (e.g., WordPress sites with simple staff pages).
4. **psql via subprocess** — always works for DB operations.

## Recommended Discovery Pattern for Future Cycles

Since NPI is saturated and most web sources are JS-rendered/blocked:

1. Use `web_search` TOOL to discover individual practitioner/business URLs (limited to ~30 queries per turn to stay under the 50-call limit)
2. Filter results to business domains (skip Wikipedia, social media, directories)
3. For each promising URL, use `curl -sL --compressed` to fetch the page
4. Search for `/about/`, `/meet-the-team`, `/our-team`, `/staff` subpages
5. Extract names from `<h1>-<h4>` tags and JSON-LD `"name"` fields
6. Extract emails from `mailto:` links and regex
7. Deduplicate via NPI number (for NPI sources) or name+city (for web sources) against `people.people`
8. Insert via the single-session staging table pattern from `fresno-npi-discovery` skill

## Leads Found This Session (from snippets, pending verification)

| Name | Source | Location | Notes |
|------|--------|----------|-------|
| Jana Mowrer, RDN | HealthProfs | Fresno, CA 93711 | Already in DB from Aug 22 cycle |
| Wel Nutrition | HealthProfs | Fresno, CA 93720 | Business listing, not individual |
| Tina Shannon | LinkedIn | Madera, CA | doTERRA Wellness Advocate |
| Emily M. Thoene, RD | LinkedIn | Fresno, CA | Nutrition Therapy Essentials |
| Elsa Carrillo, RD | faynutrition.com | Fresno, CA 93721 | Website may have contact page |
| Kaleb Tatum | Tatum's Training | Clovis, CA | NASM certified trainer |
| John Emerzian, D.C. | LinkedIn | Fresno, CA | Chiropractor |
| Jay Cordero | feedspot.com | Fresno, CA | Personal trainer @cencal.barbell |
| Hunter Bachman | Fresno Church | Fresno, CA | Worship & Youth Leader |

**Total new leads to insert:** ~0 (most are already in DB or require follow-up page visits that failed due to JS/403)