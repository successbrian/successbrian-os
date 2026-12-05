# Production Tracker Alert Firing & Deduplication Pattern

## Trigger
Production tracker (`production_tracker.py`) runs hourly and fires alerts when metrics fall below thresholds. Alert deduplication prevents flooding by checking for existing unacknowledged unresolved alerts before creating new rows.

## Detection Procedure
1. Run production tracker: `timeout 120 python3 /home/agents/workspace/scripts/production_tracker.py`
2. Check active unacknowledged unresolved alerts:
   ```sql
   SELECT pipeline_name, metric_name, severity, current_value, threshold_value, triggered_at
   FROM production_alerts
   WHERE acknowledged = false AND resolved = false
   ORDER BY triggered_at DESC;
   ```
3. Compare new metrics against existing alerts — if (pipeline_name, metric_name) already has an unacknowledged unresolved alert, the tracker updates the hourly snapshot but does NOT create a new alert row.

## Layer 1 — Scheduler Health
- Cron job dispatched successfully (`last_status: ok`, recent `last_run_at`)
- But metric values may still be zero due to downstream dependencies

## Layer 2 — Data & Dependency Health
- **Correct table queries**: Followup jobs must query `people.email_tracking`, not `lead_scraper.email_events`
- **Upstream dependency health**: DeepSeek API balance, external API rate limits (eBay 429), Playwright/WAF blocks
- `"service healthy" ≠ "data produced"` — verified by Vera enrichment case: service running but DeepSeek negative balance hard stop = 0 throughput

## Key Session Learnings (Sep 7 2026)
- **3 new critical alerts**: oliabo_leads.leads_with_email_hour, vera_enricher.vera_throughput, email_engagement.email_engagement_hour
- **Deduplication in action**: revenue_hour was a repeat from prior unacknowledged state — tracker updated snapshot but didn't create duplicate alert
- **DeepSeek hard stop**: vera_enricher.vera_throughput 0.0/100.0 due to −$0.35 balance, not service failure
- **Two-layer interaction**: Cron scheduler healthy but production metrics zero — must verify Layer 2 (correct tables) AND Layer 3 (API balances, rate limits)
- **Mastodon niche verticals**: Working B2B channel (10 EVOO prospects) — replicate across professional verticals
- **115 people records NULL occupation**: blocks targeted enrichment routing — add NOT NULL + default 'unknown' at ingestion
- **10 stale leads (>3d in new/empty status)**: need triage (bump/reassign/mark-cold)
- **Disk/memory improvement**: 73% free (484G), load 19.63 (down from 54.84)

## Pitfalls
- Assuming scheduler health = data output; not checking both layers (scheduler + tables + dependencies)
- Stale `last_run_at` persists for weeks without triggering alerts
- Missing DeepSeek balance monitoring — negative balance = hard stop, not forecast
- Not verifying upstream dependencies (API keys, rate limits) alongside cron/scheduler health
- Production tracker alert flooding when deduplication is bypassed

## See Also
- `references/sep7-2026-session-learnings.md` — full Sep 7 2026 session learnings
- `two-layer-cron-bug-pattern` skill — two-layer cron bug pattern detection and resolution
- `vera-enrichment-operations` skill — Vera enrichment pipeline health monitoring