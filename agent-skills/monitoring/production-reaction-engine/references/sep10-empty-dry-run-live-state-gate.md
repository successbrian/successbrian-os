# Empty dry-run live-state gate

Use this when `production_reactions.py --dry-run` returns `No active alerts to react to.` An empty dry-run only proves that there are no unacknowledged alerts; it does not prove that the underlying metrics are healthy.

## Verified sequence

1. Query the alert state matrix in `ecosystem_central.production_alerts`:
   `resolved=false, acknowledged=false` is the only bucket the reaction engine processes.
2. Collapse `resolved=false, acknowledged=true` debt with `DISTINCT ON (pipeline_name, metric_name)`, ordered by `triggered_at DESC`.
3. Join each pair to the latest `production_hourly` row, ordered by `hour_bucket DESC`.
4. Evaluate the latest bucket, not the stale `current_value` stored on the alert.
5. Apply the decision table below before considering any mutation or escalation.

## Decision table

| Latest bucket | Action |
|---|---|
| `alert_triggered=false`, or metric recovered above target | Treat as stale alert debt; do not fix or escalate. |
| `alert_triggered=true` on an old bucket for a deprecated metric | Ignore the metric and clean up stale alert debt; do not restart workers. |
| Current below-target bucket with `alert_triggered=true`, active cooldown | Suppress duplicate escalation; do not repeat a known root cause. |
| Current below-target bucket with `alert_triggered=true`, expired cooldown, real state-changing fix, and provider preconditions pass | Execute the targeted fix, then re-check live state. |
| DeepSeek-dependent metric with missing key, negative balance, or auth/payment hard-stop | Skip worker restart and follow the provider hard-stop procedure. |

## Sep 10 verification example

The dry-run was empty, while `production_alerts` contained acknowledged-but-unresolved debt. The latest-bucket join separated real failures from stale debt:

- `msv_pipeline.msv_enrich_throughput` had an acknowledged historical alert, but its latest bucket was `756/1250` with `alert_triggered=false`; it was recovered and required no fix.
- `oliabo_leads.leads_produced_hour` had an acknowledged historical alert, but its latest bucket was `114/45` with `alert_triggered=false`; it was recovered and required no fix.
- `msv_pipeline.msv_lookup_throughput` still showed `alert_triggered=true`, but its latest bucket was from September 2 and the metric is deprecated; it was stale alert debt, not a worker-restart candidate.
- The current email/Oliabo/revenue/Vera failures remained real, but DeepSeek was deprovisioned and the revenue alert was inside its six-hour cooldown, so no mutation or new escalation was eligible.

## Pitfalls

- Never use the alert row's `current_value` as proof of present health; it is a snapshot from trigger time.
- Never treat an acknowledged alert as new work without checking the latest metric bucket.
- Do not restart a worker for a deprecated or stale metric merely because its old alert row still says `alert_triggered=true`.
- Keep the compact gate read-only until a candidate passes live-state, cooldown, root-cause, and provider checks.
