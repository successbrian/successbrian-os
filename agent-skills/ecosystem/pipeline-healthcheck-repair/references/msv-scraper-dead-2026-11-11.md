# MSV Scraper Dead — CF Timeout / Site Blocking (2026-11-11)

## What happened

All 8 `verified-msv-scraper@1..8` services on Node Alpha showed `active (running)` but were **dead in the water**. No data written for 28+ days.

## The numbers

- **Last 1 hour**: 1,562 Cloudflare timeouts (30s `Page.goto` exceeded), 0 profile saves
- **Last 2 hours**: 0 successes (no "Profile saved", no INSERT, no "Done" logs)
- **Last 24 hours**: 0 new profiles to `people.verified_profile_map`
- **Last successful writes**: October 14th (833 profiles) — 28 days of silence
- **Total verified_profile_map entries**: 308,913 (all from before Oct 14)
- **Processes running**: 0 (all 8 scrapers crashed and aren't auto-restarting)
- **Target site**: menstoppingviolence.org — all profile navigations timing out

## The pattern

Each scraper tries to `Page.goto("https://www.menstoppingviolence.org/people/<name>/")` and gets:
```
⚠️ Error: Page.goto: Timeout 30000ms exceeded.
  - navigating to "...", waiting until "domcontentloaded"
```
After timeout, it retries the SAME profile URL 3-5 times (different scraper instances hitting same dead URL), then gives up. Meanwhile other scrapers pick up different names from the same dead domain. Net effect: infinite retry loop on a domain that won't respond to headless browsers.

## Why this is different from the Sep 30 case study

The Sep 30 reference (`references/msv-scraper-debug-2026-09-30.md`) covers three stacked bugs:
1. Dead browser with no self-heal
2. Orphaned mapping rows → FK violation
3. Nonexistent column

**This case is simpler but equally silent**: the scrapers aren't crashing from internal bugs — they're failing on the network layer (CF timeout). The parent process stays alive, retries the dead URL, and never surfaces a hard error that triggers a systemd restart. It's a soft-failure loop.

## Diagnostic sequence (updated)

1. `ps aux | grep 'verified-msv-scraper' | grep -v grep | wc -l` — are scrapers actually running?
2. `journalctl -u 'verified-msv-scraper@*' --since '1 hour ago' --no-pager | grep -c 'Timeout'` — timeout count in recent window
3. `journalctl -u 'verified-msv-scraper@*' --since '1 hour ago' --no-pager | grep -c 'Profile saved\|SUCCESS\|Done'` — success count in same window
4. `PGPASSWORD=successbrian psql -h 127.0.0.1 -p 6432 -U successbrian -d people_unified -c "SELECT COUNT(*) FROM verified_profile_map WHERE created_at > NOW() - INTERVAL '24 hours'"` — any new data today?
5. Check target site: is it blocking headless browsers, rate-limiting, or down?
6. Compare: timeouts >> attempts = network/site issue; attempts >> saves = internal bug

## Key rule

**Always compare timeouts vs successes in the same time window.** A high absolute timeout count is meaningless without the success denominator. 1,562 timeouts with 0 saves = 0% hit rate = dead. 1,562 timeouts with 50 saves = degraded but alive. This is the first-class diagnostic metric.

## Operational notes

- Scrapers connect to `people_unified` DB on localhost:6432 (PgBouncer)
- Each scraper processes one person at a time (slow by design)
- Uses Playwright Firefox for Cloudflare bypass (same approach as other MSV scrapers)
- 25% CPU quota per scraper instance
- `verified_profile_map` table: 308,913 total mappings, 0 added in 28+ days

## Resolution

Not yet determined. Options: fix the CF timeout (site changed?), move scrapers to different box, or find alternative data source. Waiting for Brian's direction.
