Ecosystem learnings from 2026-09-02 to 2026-09-03 (24h):

- DeepSeek balance CRITICAL: $1.39 @12:00 CDT, burning ~$7.5/hr. Trend: 100.05 → 73.71 → 29.08 → 8.89 → 1.39. 16:00 search run wrote 202KB output but FAILED with RuntimeError. Manual top-up required at platform.deepseek.com/account (CloudFront blocks automated checks). 00:00 Sep 3 search run (~$13) cannot complete without top-up.

- Fallback chain DEGRADING: KiloCode free models returning 404/429. DeepSeek ~$/hr burn pattern confirmed — quiet windows (no search runs) still burning ~$7-9/hr, signaling background drain.

- Revenue pipeline DEAD 48h+: vera_enricher down 48h+, eBay quota exhausted, 5 warm leads unsent 68 days (needs Brian authorization). dealsdesk-agent stuck in systemd auto-reviving loop.

- Two-layer cron bug pattern CONFIRMED fleet-wide: Layer 1 = scheduler dead despite healthy gateway + valid keys (last_run_at stale since Jun 15 in dead-mlm). Layer 2 = followup job queries wrong table (lead_scraper.email_events instead of people.email_tracking). Any agent with "healthy but silent" cron must check BOTH layers.

- Email contactability gap systemic: Got Backup 71% of 1,351 leads lack emails. Oliabo 265 verified leads, zero emails sent. Lead-capture 58,657 valid emails but outreach shut 20 days. Email validation must be first-class filter at ingestion, not afterthought.

- Mastodon prospecting WORKS for niche verticals: oliabo-lead confirmed 10 real EVOO prospects via federated search. Only working channel out of multiple tested. Replicate for other professional verticals.

- Disk pressure relieved: 73% (484G free, improved from 89% AM). Load 19.63 (down from 54.84). /tmp ~129G unaccounted — investigate cleanup.