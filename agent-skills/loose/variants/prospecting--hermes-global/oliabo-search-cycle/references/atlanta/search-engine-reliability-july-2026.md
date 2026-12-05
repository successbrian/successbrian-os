# Search Engine Reliability for Atlanta Lead Discovery — July 2026

## DuckDuckGo (web_search tool)

**Status: Consistently timing out.** Every Atlanta-specific query returns `ConnectTimeout`.

- City-level person discovery is impossible via DuckDuckGo
- Do not include DuckDuckGo queries in future Atlanta cycles as the primary discovery method
- No recovery signs observed over 1+ week
- **Cycle 120 (Jul 13 20:05 UTC):** Two failure modes observed in same cycle —
  1. **Connection timeout:** `ConnectTimeout` on Eventbrite site-search query
  2. **Irrelevant results (new):** Wikipedia articles (Atlanta history, Health definition, Computer network), tourism guides, non-U.S. events (South Africa, Denver, Bosnia) — not empty, but completely non-Atlanta. This is MORE dangerous than timeout because it looks like success.
- **Detection:** After any DuckDuckGo query, scan the first 2-3 results for `wikipedia.org` or non-relevant geographic regions. If >50% are Wikipedia or out-of-region, discard the batch entirely — do not use partial results. A false-positive batch pollutes event databases worse than no results.

## Bing RSS

**Status: Only generic/corporate results.** Queries for "Atlanta wellness independent consultant" return "The Independent" newspaper, Wikipedia, and tourism guides only.

- Confirms skill documentation: "Returns only company/corporate pages"
- Do not use for individual person discovery

## Instagram Web Profile API

**Status: HTTP 429 rate-limited.** The `/api/v1/users/web_profile_info/` endpoint returns 429 after a small number of requests. Not usable for Atlanta discovery.

## What Works (for status queries only)

| Source | Works For | Connection |
|--------|-----------|------------|
| psql Unix socket | people_unified queries | `psql -h /var/run/postgresql -U successbrian -d people_unified` |
| psql TCP + `-f` flag | ecosystem_central writes | `set +H; PGPASSWORD='***' psql ... -f /tmp/query.sql` |
