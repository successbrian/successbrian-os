# Production Reaction Engine — Alert State Pitfalls

## Dry-run finds nothing but problems persist

`production_reactions.py --dry-run` filters `production_alerts` on
`resolved=false AND acknowledged=false`. When ALL alerts are
acknowledged (acknowledged=true), the script reports
"No active alerts to react to" even though metrics remain badly
broken.

**Pitfall**: A clean dry-run does NOT mean the ecosystem is healthy.
After a clean dry-run, verify root causes against live DB data:
- Check `production_hourly` for off-track metrics (`on_track=false`)
- Confirm underlying data (deal_pipeline counts, velocity_events, etc.)
- Check DeepSeek API health (most common root blocker)

## HUP may kill instead of restart

`restart_vera_worker()` sends `kill -HUP` to matched processes.
Vera enricher processes may terminate on HUP rather than reload config.
After HUP, verify the process is still running (pgrep). If not, manually
restart from the same command line.

## Multi-metric simultaneous failure → check DeepSeek first

When revenue_hour=0, emails_sent_hour=0, and enrichment metrics are all
zero or degraded simultaneously, the root cause is almost always
DeepSeek API auth failure (HTTP 401 / invalid key). The enrichment
pipeline chain MSV→Holehe→Vera→Email→Revenue all depend on it.
Verify DeepSeek API health before chasing individual symptoms.

## Alert cooldown is per (pipeline, metric) pair

`should_escalate_to_brian` checks `successbrian_outbox` for messages
matching `%{pipeline}%{metric}%` AND `%PRODUCTION ALERT%{pipeline}.{metric}%`
within the cooldown window (default 6 hours). Escalation cooldowns are
NOT global — each (pipeline, metric) pair has its own timer.
