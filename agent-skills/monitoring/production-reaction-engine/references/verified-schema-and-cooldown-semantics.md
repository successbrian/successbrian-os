# Verified Schema & Cooldown Semantics (Sep 5 2026)

## Production metrics tables (`ecosystem_central`)

| Table | Key columns | Notes |
|---|---|---|
| `production_hourly` | `pipeline_name`, `metric_name`, `metric_value`, `target_value`, `hour_bucket`, `alert_triggered`, `alert_severity` | **NOT** `value`; use `metric_value` |
| `production_daily` | `pipeline_name`, `metric_name`, `daily_total`, `target_value`, `attainment_pct`, `report_date`, `alert_triggered`, `alert_severity` | **NOT** `value`; use `daily_total` |
| `production_alerts` | `pipeline_name`, `metric_name`, `current_value`, `threshold_value`, `severity`, `triggered_at`, `acknowledged` (bool), `acknowledged_at`, `resolved` (bool), `resolved_at` | **NOT** `created_at`; booleans are real columns |
| `production_targets` | `pipeline_name`, `metric_name`, `target_hourly`, `target_daily`, `warning_threshold`, `critical_threshold`, `is_active` | Defines thresholds |
| `successbrian_outbox` | `agent`, `message_text`, `priority`, `telegram_chat_id`, `created_at` | **NO** `delivered` column |

## Cooldown semantics

- `get_active_alerts()` returns only `resolved = false` rows (acknowledged OR unacknowledged).
- Acknowledged alerts are **not** re-processed by the reaction engine — they are in cooldown.
- `should_escalate_to_brian()` counts outbox messages matching `%{pipeline}%{metric}%PRODUCTION ALERT%` within the last N hours. If count > 0, escalation is suppressed.
- **Never bypass `should_escalate_to_brian()`** — the 6-hour cooldown prevents 88x duplicate escalations per 24h (verified pre/post fix).

## Decision workflow for cron runs

1. **Dry-run first**: `python3 production_reactions.py --dry-run`
   - If output is `No active alerts to react to.` → proceed to step 2.
2. **Live DB cross-check**: query `production_hourly`/`production_daily` for latest metric values.
   - If metrics are still failing but alerts are acknowledged → proceed to step 3.
3. **Outbox cooldown check**: query `successbrian_outbox` for recent `PRODUCTION ALERT` messages from `altair` for the same pipeline+metric.
   - If cooldown is active (message exists within last 6h) → respond `[SILENT]`.
   - If cooldown expired AND metric is still failing → allow escalation.
4. **SILENT gate**: if no new unacknowledged alerts exist and cooldown is active, output exactly `[SILENT]` to suppress delivery.

## Verified state (Sep 5 2026 ~04:00 UTC)

- `get_active_alerts()` returns 0 rows.
- Latest `hour_bucket` in `production_hourly`: `2026-09-04 20:00:00-05:00` (tracker is ~3h behind current time).
- Still-failing but acknowledged metrics: `vera_enricher.vera_throughput`, `revenue.revenue_hour`, `revenue.revenue_day`, `revenue.flip_deals_24h`, `revenue.deals_sold_24h`, `oliabo_leads.leads_with_email_hour`, `email_engagement.emails_sent_hour`, `oliabo_signups.*`.
- 5 escalation messages in outbox in last 8h (latest at 20:44 UTC Sep 4) — all >6h old, cooldown expired but alerts remain acknowledged.

## SQL probes

```sql
-- Active alerts (TRUE active = unack + unres)
SELECT * FROM production_alerts WHERE resolved = false AND acknowledged = false;

-- Latest hour bucket per pipeline
SELECT DISTINCT ON (pipeline_name) pipeline_name, metric_name, metric_value, hour_bucket, alert_triggered FROM production_hourly ORDER BY pipeline_name, hour_bucket DESC;

-- Cooldown check
SELECT message_text, created_at FROM successbrian_outbox WHERE agent = 'altair' AND message_text LIKE '%PRODUCTION ALERT%' AND message_text LIKE '%{pipeline}%{metric}%' AND created_at > NOW() - INTERVAL '6 hours';
```
