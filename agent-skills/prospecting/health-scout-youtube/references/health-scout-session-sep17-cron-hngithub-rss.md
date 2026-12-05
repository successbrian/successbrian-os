# Health Scout
The user

Here is what I found: health-scout-podcast-rss, health-scout-podcast
The user message contains Turkish words "health scout" but then asks a question about updating the skill library. The user asks: "Review the conversation above and 

## Summary
HN Show HN → GitHub commit extraction as primary channel. Apple Podcasts extended terms as secondary. Reddit/Twitter/forums confirmed blocked.

## Platform Status
| Platform | Status | Evidence |
|----------|--------|----------|
| Reddit | ❌ BLOCKED | Login wall |
| Twitter/X | ❌ BLOCKED | 401 Unauthorized |
| Health forums | ❌ BLOCKED | DNS/bot detection |
| Apple Podcasts API | ✅ WORKING | Extended terms yielded 1 new lead |
| GitHub API (health) | ❌ DEAD | 2.2M results, 0 personal emails (Pitfall #20) |
| HN Show HN → GitHub | ⚠️ Degraded | 4/14 queries (~28% yield, heavy 422 attrition) |

## HN→GitHub Yield Analysis
- 14 HN authors extracted from Show HN health/fitness/wellness/diabetes/weight loss searches
- ~7 returned HTTP 422 (server-side rejection, not rate-limit)
- 5-7 returned commit emails, but most were handles/fake names
- Valid people: Tommy Mulc, Tom Kinniburgh, Jeanpierre Lerouzic, Huseyin Zengin
- **Yield: 4/14 = ~28%** (down from ~44% documented Sep 17-18)

## New Pitfall: 422 Attrition Pattern
**Symptom**: GitHub API returns HTTP 422 for ~50% of HN handles, even with proper headers and adequate spacing. This is NOT a rate-limit (which would be 403). It's a server-side rejection.

**Fix**: 
- Space HN searches 10s apart (up from 3-5s)
- Treat HTTP 422 as rate-limited: wait 60s, retry once; after 2 consecutive 422s, skip the handle
- After 3 total 422s across a session OR 5 total failures, pivot to knowledge bridge queries
- HN→GitHub is now a C channel (was A in Aug 2026, B in Sep 16-17)

## Apple Podcasts Extended Terms
12 fresh terms beyond the saturated 27-term list yielded only 1 valid lead (Lyndsie Schlabach). Extended terms are now ~90% saturated. Fresh niche terms are almost useless for health-scout prospecting.

## Insertion Method
`psql -h 127.0.0.1 -U successbrian -d people_unified -f /tmp/insert_leads.sql` with DO-block SQL file. All inserts via Python subprocess failed due to JSON escaping issues.

## Clean Leads Inserted (5)
Tommy Mulc, Tom Kinniburgh, Jeanpierre Lerouzic, Huseyin Zengin, Lyndsie Schlabach.
See `references/health-scout-session-sep17-hn-apple.md` for full details.