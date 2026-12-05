# Supplementary Sources Blocked — Fresno Metro (Verified Aug 15, 2026)

## Summary
All supplementary web sources for Fresno metro prospecting are blocked, JS-rendered, or return no usable data. This document records the verified failure modes.

## Source-by-Source Status

### Church Staff Directories
- **Status:** ❌ Blocked
- **Failure mode:** Connection timeouts in cron mode
- **Impact:** Cannot scrape clergy/staff emails
- **Workaround:** None identified

### Obituary Listing Pages
- **Status:** ❌ Blocked
- **Failure mode:** JS-rendered listing pages (Pioneer Press, Legacy.com, Star Tribune)
- **Impact:** Cannot extract survivor names or contact info
- **Workaround:** None identified for automated extraction

### Craigslist
- **Status:** ❌ Blocked
- **Failure mode:** HTTP 429 (rate limit)
- **Impact:** Cannot access resumes or gig posts
- **Workaround:** None — CL actively blocks automated access

### Chamber of Commerce Directories
- **Status:** ❌ Blocked
- **Failure mode:** JS-rendered directory (94KB HTML shell, no static listings)
- **Impact:** Cannot extract member business names/contacts
- **Workaround:** None identified

### Meetup.com
- **Status:** ❌ Useless for contacts
- **Failure mode:** Returns event metadata only (names, locations, RSVP counts)
- **Impact:** No email or phone contact info available
- **Workaround:** None — platform does not expose attendee contact data

### Bing RSS
- **Status:** ❌ Useless for contacts
- **Failure mode:** Generic nationwide results, no local business contact data
- **Impact:** No actionable Fresno-specific leads
- **Workaround:** None — RSS feeds are not city-specific

### LinkedIn
- **Status:** ❌ Blocked
- **Failure mode:** JS-rendered, login wall, aggressive bot detection
- **Impact:** Cannot scrape profiles or contact info
- **Workaround:** None identified

### WhoDoYou
- **Status:** ❌ Blocked
- **Failure mode:** 403 Access Denied
- **Impact:** Cannot access local business directory
- **Workaround:** None identified

## What Still Works

| Source | Status | Notes |
|--------|--------|-------|
| **NPI Registry API** | ⚠️ Saturated | Returns providers but all are duplicates. Use for audit only. |
| **FEC donor data** | ⚠️ Possible | Requires 1.7GB download + parse. Phone-only, no emails. |
| **Existing pipeline** | ✅ Active | 32,517 leads available for enrichment/outreach |

## Recommendation
When running Fresno metro cycles:
1. Check this file first to confirm source status
2. Do not waste cycles attempting blocked sources
3. If pipeline is mature, report state and pivot to enrichment/outreach
