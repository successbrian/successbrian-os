# Sep 11 empty-dry-run verification

## Why this run matters

`production_reactions.py --dry-run` returned:

```text
No active alerts to react to.
```

That output is not sufficient evidence that production has no open problems. The reaction engine only selects `resolved=false AND acknowledged=false` rows, while the monitoring cycle can acknowledge alerts without resolving them.

## Verified database state

A read-only query against `ecosystem_central.public.production_alerts` found:

- `unack_unresolved = 0`
- `ack_unresolved = 761`
- `resolved_total = 885`

The latest `production_hourly` bucket was current for the run and still showed `alert_triggered=true` for acknowledged candidates including:

- `vera_enricher.vera_throughput`: 0 / 100
- `email_engagement.emails_sent_hour`: 0 / 100
- `email_engagement.email_engagement_hour`: 0 / 5
- `revenue.revenue_hour`: 0 / 6.85
- `oliabo_leads.leads_with_email_hour`: 0 / 40

The outbox cooldown query found no recent `altair` `PRODUCTION ALERT` entries in the preceding six hours. That means the acknowledged rows were not a new escalation opportunity for this run.

## Decision

No unacknowledged alert existed, so the reaction engine had no eligible mutation target. The acknowledged rows were historical/open alert debt, not a new delta. The correct cron response was exactly `[SILENT]`; do not run the non-dry-run engine, restart workers, or create a new escalation from this state.

## Reusable gate

1. Run `production_reactions.py --dry-run` first.
2. If empty, query both alert states:
   ```sql
   SELECT
     COUNT(*) FILTER (WHERE resolved=false AND acknowledged=false) AS unack_unresolved,
     COUNT(*) FILTER (WHERE resolved=false AND acknowledged=true) AS ack_unresolved
   FROM production_alerts;
   ```
3. Collapse acknowledged unresolved rows with `DISTINCT ON (pipeline_name, metric_name)` and join each pair to its latest `production_hourly` bucket.
4. Treat only a current below-target bucket with `alert_triggered=true` as a live candidate.
5. If `unack_unresolved=0`, do not execute fixes or create escalations merely because `ack_unresolved>0`.
6. Return `[SILENT]` when no genuinely new fixable problem or escalation exists.

## Pitfall

Do not confuse these states:

- `acknowledged=false, resolved=false`: eligible for the reaction engine
- `acknowledged=true, resolved=false`: known/open alert debt; verify and deduplicate, but do not treat as a new delta by itself
- `resolved=true`: closed
