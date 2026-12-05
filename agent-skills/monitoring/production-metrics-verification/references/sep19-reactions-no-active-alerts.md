# Sep 19 2026 — Production Reactions: Acknowledged Alerts with Persistent Problems

## Context

`production_reactions.py --dry-run` returned "No active alerts to react to." because all `production_alerts` rows had `acknowledged=true`. However, `production_hourly` confirmed all metrics still critically below target.

## Execution Sequence When Dry-Run Returns Nothing but Problems Persist

1. Run `--dry-run` → if "No active alerts" but DB shows problems, manually execute the script's `--fix-*` diagnostic/fix functions for each confirmed problem.
2. Verify escalation cooldowns via `successbrian_outbox` (6h window from last outbox entry per pipeline.metric). If within cooldown, do NOT escalate — the script's `should_escalate_to_brian` handles it when the engine runs.
3. Execute defined auto-fixes for each confirmed problem (restart workers, run diagnostics).
4. Report deltas only: fixes executed, verified problems, Brian decisions needed.

## Sep 19 Findings

- **velocity_events**: 0 events in 7 days, last data July 11. Confirmed dead (Pattern 9 fixture — never went live). Revenue structural block; Brian decision needed on rebuild.
- **check_email_pipeline()**: Returned 0 enriched pipeline records. 303 emails added/hr but 0 sent for 2+ hours. `outreach_sender.py` processes not running (only tracker `email_tracker_server.py` on port 7070).
- **Vera**: 2 workers running (PIDs 16107 at 15:35 with 60s sleep, 29845 at 15:18 with 300s sleep). HUP'd both via `--fix-vera`.
- **Oliabo**: Steady 12/hr vs 45 target. Scrapers confirmed writing. Daily total 180 (meets daily target).
- **Cooldown status**: Last outbox batch at 10:28 CDT → cooldown expires 16:28. Revenue earlier outbox at 09:30 → cooldown expired at 15:30. But manual escalation blocked per protocol.
- **production_hourly** (ecosystem_central): columns are `metric_value` (not `value`) and `hour_bucket` (not `bucket`).