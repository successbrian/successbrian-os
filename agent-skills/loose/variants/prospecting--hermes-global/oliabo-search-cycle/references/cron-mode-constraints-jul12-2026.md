# Cron-Mode Constraints — Confirmed Jul 12, 2026 (Atlanta Cycle)

## execute_code Blocked in Cron Mode
`execute_code` with `from hermes_tools import terminal` is **unconditionally blocked**:

```
BLOCKED: execute_code runs arbitrary local Python (including subprocess calls
that bypass shell-string approval checks). Cron jobs run without a user present
to approve it.
```

**Fix:** Use bare `terminal()` calls for each command. Processing logic goes in the open turn (assistant's reasoning) or via shell pipeline (grep/cut/sort/head). Never try `from hermes_tools import ...` from inside a cron-mode execute_code.

## SearXNG Blocked — Raw IP Security
SearXNG at `http://100.118.196.66:8888` triggers `tirith:raw_ip_url` and `tirith:plain_http` security scans. Even `curl -o /tmp/out.json` to the raw IP is denied — the security guard inspects the URL string in the command and denies before any network call.

**Workarounds (none in cron mode):**
- Use a DNS name instead of raw IP
- HTTPS reverse proxy with a domain
- Otherwise, skip SearXNG entirely in cron mode — fall through to DB-only enrichment

## Browser Tool Times Out on External URLs
`browser_navigate` to external `https://` URLs consistently times out after 60 seconds in cron mode. Local/internal URLs may work. Do not depend on the browser tool for external page scraping from cron jobs.

## DuckDuckGo web_search Degradation Continues
Confirmed again Jul 12, 2026: Atlanta queries like `"Atlanta" "wellness expo" OR "health expo" 2026` returned only Wikipedia and tourism pages. DuckDuckGo has been unreliable for city-specific person discovery since at least Jul 4, 2026. Pivot to NPI, existing DB pools, or enriched sources.

## Lead Source Status During This Cycle

| Source | Status | Notes |
|--------|--------|-------|
| NPI Registry API | ✅ Complete | 80+ Atlanta suburbs, 246K GA providers |
| Church staff dirs | ✅ Complete | St. James UMC (13), Wieuca (3) = 37 staff |
| Echovita obituaries | ✅ Complete | 54 ATL name-only leads in pipeline |
| DuckDuckGo web_search | 🔴 Degraded | Wikipedia/tourism only |
| SearXNG | 🔴 Blocked | Raw IP blocked in cron mode |
| Browser tool | 🔴 Timeout | >60s on external HTTPS |
| Direct curl (Bing/Google) | 🔴 Empty | No useful results |
| ecosystem_central.mlm_leads | ⚠️ Placeholder | All 21 MLM leads have `email_needed` placeholder |
