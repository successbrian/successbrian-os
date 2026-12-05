# Sep 11 empty-dry-run live-state verification

## Verified state

At the Sep 11 production-reaction run, `production_reactions.py --dry-run` returned `No active alerts to react to.`

Live read-only verification found:

- `unack_unresolved = 0`
- `ack_unresolved = 761`
- DeepSeek balance available and non-negative: `32.65`
- `vera_enricher.service` active; its queue had `0` pending `vera_enrich` tasks

Latest `production_hourly` state for the relevant pairs:

| Pair | Latest value / target | `alert_triggered` |
|---|---:|---|
| `revenue.revenue_hour` | 0 / 6.85 | true |
| `email_engagement.email_engagement_hour` | 0 / 5 | true |
| `email_engagement.emails_sent_hour` | 0 / 100 | true |
| `oliabo_leads.leads_with_email_hour` | 0 / 40 | true |
| `vera_enricher.vera_throughput` | 86 / 100 | false |

The revenue escalation was still inside its six-hour outbox cooldown. There was no unacknowledged alert for the reaction engine to mutate, no eligible repair for the acknowledged diagnostic-only candidates, and no genuine new escalation.

## Decision

Return exactly `[SILENT]`. Do not run the non-dry-run engine, restart workers, or create a new outbox escalation merely because acknowledged alert debt remains.

## Reusable rule

When dry-run is empty:

1. Count both `resolved=false AND acknowledged=false` and `resolved=false AND acknowledged=true` rows.
2. Collapse acknowledged debt by `(pipeline_name, metric_name)` and join the latest hourly bucket.
3. Treat only a current below-target bucket with `alert_triggered=true` as a live candidate.
4. Require an unacknowledged target or a genuinely new cooldown-expired escalation opportunity before mutating state.
5. Treat `check_*` handlers as diagnostics, not repairs.
