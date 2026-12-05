# Sep 2 2026 — Daily-Metric Overnight Suppression

## Run context
- Cron: `production_tracker.py` hourly at 01:05, 01:09
- Pre-run script output: 6 critical alerts
- After patch: 2 critical alerts (MSV throughput 24%, revenue $0/hr due to blocked email pipeline)

## Suppressed alerts (legitimate overnight zeros)
| Pipeline | Metric | Target | Hour | Status |
|----------|--------|--------|------|--------|
| oliabo_signups | personal_signups_hourly | 0.042/hr (1/day) | 01:00 | Suppressed 23:00–08:00 |
| email_engagement | emails_sent_hour | 100/hr | 01:00 | Suppressed 01:00–07:00 |
| email_engagement | email_engagement_hour | 5/hr | 01:00 | Suppressed 01:00–07:00 |
| vera_enricher | vera_throughput | 100/hr | 01:00 | Suppressed when vera_backlog = 0 |

## Remaining real alerts
| Pipeline | Metric | Value | Target | Notes |
|----------|--------|-------|--------|-------|
| msv_pipeline | msv_lookup_throughput | 653 | 2708 | Browser launch failures in msv_scraper.py / msv_scraper_firefox.py |
| revenue | revenue_hour | $0 | $6.85 | Blocked by outreach.campaigns #1 in draft status (1800 emails queued, 0 sent) |

## Action items created
- #317: Fix MSV scraper browser launch failures (Firefox sandbox EPERM, Chromium path mismatch)
- #318: Activate outreach.campaigns #1 (draft → active)
- #319: Start outreach_sender.py after campaign activation

## A2A messages sent (local hub 127.0.0.1:18087)
- oliabo-lead: email pipeline blocked, campaign activation needed
- oliabo-followup: MSV throughput at 24%, browser failures
- vera: false alert cleared, queue empty = idle

## Verification
Ad-hoc script `/tmp/hermes-verify-production-tracker.py` (7/7 passed, then cleaned up):
- Mocked `write_hourly()` with patched `datetime.now()` and fake DB cursor
- Confirmed suppression windows for oliabo_signups and email_engagement
- Confirmed vera_throughput suppression when backlog=0
- Confirmed msv_lookup_throughput and revenue_hour still fire at 01:00

## Code changes
- `production_tracker.py` lines 684–719: suppression logic added to `write_hourly()`
- Suppression uses `datetime.now().hour` local-time check
- vera_backlog check reads from the same `metrics` tuple list to avoid extra DB round-trip
