# Production Reactions Manual Escalation — Sep 18 2026

## Problem
`production_reactions.py --dry-run` returns "No active alerts to react to" when all alerts are `acknowledged=true` (filter: `resolved=false AND acknowledged=false`). But problems can persist in acknowledged-but-unresolved alerts indefinitely.

## Workaround
1. Run dry-run to confirm nothing to auto-process
2. Manually verify live metrics via direct DB queries (velocity_events freshness, deal_pipeline status, people.pipelines activity, process check via ps aux)
3. Execute fixes directly (HUP or restart workers)
4. Escalate via direct DB inserts into BOTH production_alerts + successbrian_outbox

## Escalation Format (Critical for cooldown)
The `should_escalate_to_brian()` function checks successbrian_outbox for TWO patterns: `%{pipeline}%{metric}%` AND `%PRODUCTION ALERT%{pipeline}.{metric}%`. Both must match.

- production_alerts message must start with `ESCALATED:`
- successbrian_outbox message must contain `PRODUCTION ALERT: {pipeline}.{metric}` AND `ESCALATED:`
- Cooldown window: 6 hours per metric

## Vera Enricher HUP Warning
HUP is FATAL for vera_enricher.py. Only full systemd restart is safe. See `references/vera-enricher-hup-fatal-2026-09-18.md`.
