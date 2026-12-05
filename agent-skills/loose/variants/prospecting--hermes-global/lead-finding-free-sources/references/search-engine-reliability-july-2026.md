# Search Engine Reliability — July 2026

## DuckDuckGo (web_search tool)

**Status (Jul 10, 2026): Consistently timing out.** Not just "low quality for city-level discovery" — the web_search tool now consistently returns timeout/failure for all Atlanta-specific queries.

### Observed Behavior

- **Atlanta health/wellness queries:** `ConnectTimeout('timed out')` returned on every attempt
- **Church staff/directory queries:** Same timeout behavior
- **MLM consultant queries:** Same timeout behavior
- **Generic queries** (non-Atlanta): May still work, but city-level person discovery is impossible

### What To Do

- DuckDuckGo is **not usable** for any Atlanta-specific lead discovery
- Do NOT include DuckDuckGo queries in Atlanta search cycles
- If a query fails with `ConnectTimeout`, do not retry — move on to another source
- No signs this will self-resolve (consistent across multiple cycles over 1+ week)

## Bing RSS (Bing search + format=rss)

**Status (Jul 10, 2026): Only returns generic/corporate results for Atlanta queries.**

### Observed Behavior

- Queries for "Atlanta wellness independent consultant" → returns only "The Independent" newspaper, Wikipedia, and tourism guides
- Site-specific queries (`site:about.me Atlanta wellness`) → same tourist results
- No individual consultant profiles appear in results
- RSS limited to ~10 results per query

### What To Do

- Bing RSS is **not usable** for individual person discovery
- Confirmed skill documentation: "Returns only company/corporate pages, not individual consultant profiles"
- Use only as absolute fallback when no search engine works at all (for cache-then-retry-later strategy)

## Instagram API

**Status (Jul 10, 2026): Rate-limited (HTTP 429).**

The Instagram web profile API at `/api/v1/users/web_profile_info/` returns HTTP 429 after a small number of requests. This is likely due to:
- Shared IP making too many requests (used by all Oliabo agents)
- No authentication/cookies making the endpoint more aggressive with rate limits

Rate limit may reset after unknown cooldown period. Do not rely on this API for Atlanta lead discovery.

## Working Fallbacks (as of Jul 10, 2026)

| Source | Status | Notes |
|--------|--------|-------|
| NPI Registry API | ✅ Working (but fully exhausted for ATL) | 2 complete runs, 0 new providers |
| Echovita sitemap | ⚠️ GA entries found but deceased-only | 90 GA entries, JS-rendered shells |
| psql local socket | ✅ Working | `psql -h /var/run/postgresql -U successbrian -d people_unified` |
| psql TCP (memory_writer) | ⚠️ Working with `-f` flag approach | `!` in password breaks env var approach; use `psql -f file.sql` |
| A2A hub | ✅ Working | 9 agents active, message send/receive OK |
