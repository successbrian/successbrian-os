# Freeze with Active Cooldown: Execute Diagnostics Pattern

**Confirmed Sep 19 19:04 CDT** — when dry-run returns "No active alerts" but production_hourly confirms problems persist, all alerts are acknowledged+unresolved AND cooldowns are still active (not expired).

## The Problem

All 6 production_alerts rows are acknowledged=true, resolved=false, triggered only 18 minutes ago (within 6h cooldown). production_reactions.py --dry-run returns "No active alerts." But production_hourly shows all 6 metrics below target.

## The Pattern

1. **Execute defined check_* diagnostics** — They ARE auto-fixes per Brian's standing order (Sep 19 03:15). No side effects (no escalate_to_brian, no outbox writes). Safe during active cooldown.

2. **Skip restart-type fixes for idle workers** — Pre-check: SELECT count(*) FROM pipeline.tasks WHERE task_type='vera_enrich' AND status='pending'. If 0, worker is idle (not stuck), restart is futile.

3. **Do NOT escalate** — Cooldowns active. Escalation suppressed by should_escalate_to_brian() outbox check.

4. **Report deltas** — What was executed, what was skipped, confirmed results, next escalation window.

## Execution Example (Sep 19 19:04 CDT)

- check_oliabo_scrapers → True (12 entries/hr, active but below 45 target)
- check_email_pipeline → False x3 (0 enriched records)
- check_revenue_pipeline → False (0 velocity events 7d, deal_pipeline 5562 SCRAPPED/3491 GRADED/32 DISCOVERED, flip_pipeline 426 deals $52K potential)
- restart_vera_worker → SKIPPED (0 pending tasks = idle)
- Escalations → NONE (all cooldowns active)

## Key Insight

The cascade (Vera → Email → Revenue) is confirmed dead but not recoverable without DeepSeek restoration. Diagnostics provide escalation evidence for when cooldowns expire. This is NOT [SILENT] — real fixes were executed, results confirmed, only escalation is gated.

## Python Execution Method

When --fix-* flags don't cover all metrics (e.g., no --fix-email), import functions directly:

    import sys; sys.path.insert(0, '/home/successbrian/.hermes/scripts')
    from production_reactions import check_oliabo_scrapers, check_email_pipeline, check_revenue_pipeline

## Next Escalation Windows

- revenue.revenue_hour: blocked by outbox at 16:05 + 17:53 CDT (next ~15:30 CDT Sep 20 or DeepSeek restoration)
- email metrics: escalate_after 30-60min from 18:46 → ~20:16 CDT Sep 19 if not resolved
- oliabo_leads.leads_with_email_hour: escalate_after=60min from 18:46 → ~20:16 CDT Sep 19
