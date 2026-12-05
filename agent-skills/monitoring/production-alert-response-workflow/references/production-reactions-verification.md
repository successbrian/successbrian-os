# Production Reactions Verification Loop

When running `production_reactions.py` (cron: every 15 min), follow this verification sequence before reporting results.

## Verification Order

1. **Dry run first**: `python3 production_reactions.py --dry-run`
2. **Direct DB check for active alerts**: Query `production_alerts WHERE resolved = false AND acknowledged = false` — confirm the script's filter matches direct query results
3. **Check for resolved-but-unacknowledged alerts**: Alerts with `resolved=true, acknowledged=false` exist in the DB but are correctly skipped by the script (they're resolved). Do NOT treat these as actionable.
4. **Verify cooldown status**: Query `successbrian_outbox` for PRODUCTION ALERT messages from `altair` within the last 6 hours. Any (pipeline, metric) pair with a recent escalation must NOT be re-escalated.
5. **Live metric verification**: Cross-check `production_hourly` table for current values of critical metrics (revenue_hour, vera_throughput, email_engagement_hour) to confirm whether underlying problems still exist.
6. **Execute**: Only run fixes for metrics that have a defined auto-fix AND where live DB verification confirms the problem still exists AND the cooldown has expired.

## Key Pitfalls

- **"Resolved but unacknowledged" traps**: When checking `production_alerts`, `resolved=true, acknowledged=false` means the alert was resolved but the resolution was never acknowledged by the system. These are NOT actionable — the script correctly ignores them. Only `resolved=false AND acknowledged=false` triggers reactions.
- **Cooldown math**: The `should_escalate_to_brian` cooldown is 6 hours from the last outbox message for that pipeline.metric pair. When close to expiry, a minor timing shift could make it eligible — check `EXTRACT(EPOCH FROM (NOW() - min_escalation)/3600)` if uncertain.
- **personal_signups_hourly is DEPRECATED** — do not react to it (broken 0.0416/hr threshold that fired every hour).

## Alert Lifecycle States

| resolved | acknowledged | Meaning | Action |
|----------|-------------|---------|--------|
| false | false | ACTIVE — needs reaction | Auto-fix or escalate |
| false | true | Being worked on | Skip (acknowledged) |
| true | false | Resolved but never acknowledged | Skip (resolved) |
| true | true | Resolved and acknowledged | Skip (done) |
