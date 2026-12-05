# Sep 11 dry-run candidate: diagnostic-only reaction with active cooldown

## Why this reference exists

A dry-run can surface an alert even when the mapped handler only diagnoses the problem and cannot repair it. The phrase `Would execute fix function` is not proof that a real mutation is eligible.

## Verified case

- Dry-run candidate: `revenue.revenue_hour` at `0.0` against target `6.85`.
- Live latest bucket: `production_hourly.hour_bucket = 2026-09-11 02:00:00-05`, `metric_value = 0.0`, `alert_triggered = true`.
- Live revenue sinks: `flip_sales_hour = 0`, `sales_orders_hour = 0`, `content_revenue_hour = 0`; `deal_pipeline` had 426 deals and $52,212.14 potential profit, but no sold/settled deals.
- Handler: `check_revenue_pipeline()` only reads and prints diagnostic state; it does not restart a worker, reset a queue, or otherwise repair revenue flow.
- Cooldown: an existing `successbrian_outbox` escalation for `revenue.revenue_hour` was inside the six-hour window.
- DeepSeek check: balance was non-negative (`40.70`), so there was no provider hard-stop; this did not make the diagnostic handler a repair.

## Decision

Do not run the non-dry-run reaction engine merely to acknowledge or re-diagnose an alert. With no real auto-fix and an active cooldown, there was no new fixable delta. The correct cron response was exactly `[SILENT]`.

## Reusable rule

Before any non-dry-run execution, classify the mapped handler:

- **Real auto-fix:** restart/HUP, queue reset, service start, or another state-changing repair. It still requires live-state failure, provider/service preconditions, cooldown, and root-cause dedup checks.
- **Diagnostic-only:** `check_*`/read-only handlers. They can inform an escalation decision but are not fixes. Do not treat them as permission to mutate alert state or rerun the engine.

See the umbrella skill's dry-run → live-state → cooldown → root-cause gate before acting.
