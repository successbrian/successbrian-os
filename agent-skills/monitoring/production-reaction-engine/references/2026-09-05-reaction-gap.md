# Session: 2026-09-05 Reaction Gap — Sep 5 Cron Run

## Problem
`email_engagement.email_engagement_hour` alert fires every hour (0.0 vs 5.0 target). Pre-run script reported "No reaction defined" and investigation revealed the reaction map was MISSING this key entirely (only had `emails_sent_hour`).

## Root Cause
The `production_reactions.py` reaction map had a gap: it was missing the `email_engagement.email_engagement_hour` key. Only `email_engagement.emails_sent_hour` was defined.

Actual reaction map BEFORE fix (lines 468-472):
```python
"email_engagement.emails_sent_hour": {
    "fix": check_email_pipeline,
    "escalate_after_minutes": 30,
    "description": "No emails being sent",
},
// NOTE: email_engagement.email_engagement_hour WAS MISSING
```

## Live DB Verification (Sep 5, ~15:04 CDT - BEFORE fix)
```bash
=== ACTIVE UNACKNOWLEDGED/UNRESOLVED ALERTS ====
(1442, 'email_engagement', 'email_engagement_hour', 0.0, 5.0, False, False, 2026-09-05 13:30:45 CDT)
```

## Dry-Run Output (BEFORE fix - actual script)
```bash
=== PRODUCTION REACTIONS (1 alerts) ====

  No reaction defined for email_engagement.email_engagement_hour
```

## Fix Applied
Added missing reaction map entry:
```python
"email_engagement.email_engagement_hour": {
    "fix": check_email_pipeline,
    "escalate_after_minutes": 30,
    "description": "Engagement (opens+clicks) at zero",
},
```

## Live DB Verification (Sep 5, ~18:15 CDT - AFTER fix)
```bash
=== Alerts after processing ====
email_engagement.email_engagement_hour | ack=True at=18:15:27.482553-05:00
vera_enricher.vera_throughput | ack=True at=18:15:27.443024-05:00
revenue.revenue_hour | ack=True at=18:15:27.421601-05:00
msv_pipeline.msv_enrich_throughput | ack=True at=18:15:26.792742-05:00
```

## Dry-Run Output (AFTER fix)
```bash
=== PRODUCTION REACTIONS (0 alerts) ====
No active alerts to react to.
```

## Key Learning
**Always verify reaction map keys against live alert metric names**. Pre-run scripts, header comments, and even recent references can be outdated or incorrect. The `--dry-run` flag is the authoritative source for what reactions are defined.

**Verification procedure:**
1. Check live alerts: `SELECT pipeline_name, metric_name FROM production_alerts WHERE resolved = false AND acknowledged = false`
2. Check reaction map: `grep -A2 -B2 '"pipeline.metric"' production_reactions.py`
3. Run dry-run: `python3 production_reactions.py --dry-run`
4. Fix gaps by adding missing keys to the reactions dict

## Outcome
Fix executed, all 4 active alerts acknowledged, and escalations sent to Brian for vera_enricher (DeepSeek hard-stop) and email_engagement (reaction map gap).
