# Sep 10 Empty Dry-Run Verification

## Verified sequence

1. Ran the canonical reaction engine with bytecode disabled:
   `python3 -B /home/successbrian/.hermes/profiles/altair/scripts/production_reactions.py --dry-run`
2. Output was exactly `No active alerts to react to.`
3. Queried `production_alerts` directly. There were 0 unacknowledged unresolved rows and 761 acknowledged unresolved rows.
4. Collapsed acknowledged unresolved rows with `DISTINCT ON (pipeline_name, metric_name)` and joined each pair to the latest `production_hourly` bucket.
5. The latest bucket still showed current critical failures for:
   - `email_engagement.email_engagement_hour` = 0 / 5
   - `email_engagement.emails_sent_hour` = 0 / 100
   - `oliabo_leads.leads_with_email_hour` = 1 / 40
   - `revenue.revenue_hour` = 0 / 6.85
   - `vera_enricher.vera_throughput` = 0 / 100
6. Checked the exact 6-hour outbox cooldown patterns. `revenue.revenue_hour` had a recent escalation; the other four did not.
7. Checked the active Altair profile and the balance-check profile for a DeepSeek key. Both lacked `DEEPSEEK_API_KEY`; the balance helper returned `KEY_NOT_FOUND`. This is a provider hard stop, so Vera restart and DeepSeek-dependent email/Oliabo fixes were not eligible.
8. No new fixable mutation was executed. Correct cron output was `[SILENT]`.

## Schema checks that mattered

`production_hourly` columns include `metric_value`, `target_value`, `alert_triggered`, `hour_bucket`, and `recorded_at`. It does not have `threshold_value`. Ad-hoc SQL must use `target_value` for the target.

`successbrian_outbox` has `agent`, `message_text`, `urls`, `priority`, `telegram_message_id`, `telegram_chat_id`, and `created_at`. It does not have `pipeline_name` or `metric_name`; cooldown checks must use the two `message_text LIKE` patterns implemented by `should_escalate_to_brian()`.

## Reaction-map discrepancy

The executable `reactions` map contains a handler for `email_engagement.email_engagement_hour`, but the display-only `reaction_keys` map in `show_alerts_and_reactions()` omits it. Therefore `--alerts` can say `NO AUTO-REACTION` even though `--dry-run` has an executable handler. Trust the executable map and actual dry-run output, and synchronize both maps when changing reactions.

## Deprecated-metric audit

The user-facing alerting contract says `personal_signups_hourly` was removed, but the current `production_reactions.py` still contains reaction entries for `oliabo_signups.personal_signups_hourly`, `personal_signups_daily`, and `personal_signups_monthly`. Treat this as cleanup debt, not as a reason to react to those metrics. Remove the runtime `reactions` entries and resolve stale alert rows, then verify with `python3 -B ... --dry-run`, `production_alerts`, and `production_hourly`.
