# Cron-Mode Web Source Status — Fresno (Aug 22, 2026)

## Executive Summary
In cron mode, **NPI Registry API is the ONLY productive discovery source** for Fresno metro. All web-based sources (Google, DuckDuckGo, Bing, Instagram, MLM finders, business directories) are blocked, JS-rendered, or return no results.

## Testing Methodology
All sources were tested via `curl -sL --compressed -A "Mozilla/5.0"` in the cron environment. The `web_search` and `web_extract` tools were also tested.

## Source-by-Source Status

### NPI Registry API ✅ Working
- **Endpoint:** `https://npiregistry.cms.hhs.gov/api/?version=2.1&state=CA&city=fresno&...`
- **Result:** 374 new healthcare/wellness providers discovered (Aug 22)
- **Notes:** Free, no auth, reliable. Returns JSON. Must URL-encode taxonomy parameter. ALL CAPS name regex required.

### Google Search ❌ Blocked — CAPTCHA
- **Method:** `curl -sL "https://www.google.com/search?q=..."`
- **Result:** Returns CAPTCHA challenge page, not search results
- **Notes:** Even with `User-Agent: Mozilla/5.0` header, Google serves CAPTCHA to cron environment IPs

### DuckDuckGo ❌ Blocked — No Results
- **Method:** `web_search` tool (DDG backend) and `curl "https://html.duckduckgo.com/html/?q=..."`
- **Result:**
  - web_search tool: returns Pinterest/Instagram viewer results, not business pages
  - DDG HTML: empty response or timeout
- **Notes:** DDG is unreliable in cron mode per existing skill docs. web_search tool uses DDG backend.

### Bing Search ❌ Blocked — No Useful Results
- **Method:** `curl "https://www.bing.com/search?q=..."`
- **Result:** Returns search results but landing pages contain no contact info

### web_extract Tool ❌ Not Configured
- **Error:** "Set web.extract_backend to firecrawl, tavily, exa, or parallel."
- **Notes:** Tool is not configured for direct URL content extraction in this environment

### web_search Tool ⚠️ Low Yield
- **Backend:** DuckDuckGo (unreliable in cron mode)
- **Result:** Returns 1-3 results, but they are Pinterest pins, Instagram profile viewers, and unrelated sites
- **Notes:** Can find blog URLs but cannot extract content from them

### SearXNG ❌ Blocked — Raw IP
- **Endpoint:** `http://100.118.196.66:8888`
- **Result:** Completely blocked in cron mode

### A2A Hub ❌ Blocked — Raw IP
- **Endpoint:** `http://100.118.196.66:18087`
- **Result:** Returns 404 on /rpc endpoint
- **Notes:** Use `lead_scraper.agent_reports` table for reporting instead

### Instagram API ❌ Blocked — JSON Parse Errors
- **Endpoint:** `https://www.instagram.com/api/v1/users/web_profile_info/?username={username}`
- **Result:** JSON parse errors on all 3 wellness usernames tested

### MLM Finder Pages ❌ Blocked — JS-Rendered
- **Tested:** Arbonne, Beachbody, Norwex, Scentsy, Young Living, doTERRA, Avon, Pampered Chef, Mary Kay, Tupperware
- **Result:** All return JS-rendered shells or redirects (417-275 chars of HTML, no consultant data)
- **Exception:** Scentsy had 9 inline JSON objects but extracted as "Consultant Consultant Consultant" (noise)
- **Notes:** These pages require JavaScript execution (browser-based extraction)

### Yelp / Healthgrades / Zocdoc ❌ Blocked — JS-Rendered
- **Result:** 0 emails, 0 names, 0 Fresno phones extracted

### Chamber of Commerce ❌ Blocked — JS-Rendered
- **Tested:** Fresno Chamber of Commerce directory
- **Result:** JS-heavy page, no member data in static HTML

### Craigslist ❌ Blocked — No Results
- **Tested:** `https://fresno.craigslist.org/search/res` (resumes)
- **Result:** Empty response

### School Directories ❌ Noise Only
- **Tested:** Fresno Unified School District staff directory
- **Result:** Navigation HTML only, no staff names, roles, or emails

## Working Pattern for Cron Mode
When all web sources are blocked:
1. **NPI Registry API** — use edge taxonomy discovery (253+ taxonomy-city combinations)
2. **FEC donor data** — 2,528 wellness/MLM donors already in pipeline with phone but no email
3. **Existing pipeline enrichment** — 107,866 high-score prospects with 90,454 email addresses

## Recommendation
Do not attempt web-based discovery in cron mode. Focus on NPI edge taxonomy discovery and enrichment of existing pipeline.