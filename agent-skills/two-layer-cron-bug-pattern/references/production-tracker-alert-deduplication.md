# Production Tracker Alert Deduplication

**Trigger**: Critical metrics fall below threshold across multiple pipelines (oliabo_leads, vera_enricher, email_engagement).

**Detection**: Production tracker fires 3 new critical alerts when:
- `oliabo_leads.leads_with_email_hour` = 0 (target: 40.0)
- `vera_enricher.vera_throughput` = 0.0/100.0 (target: >0 tasks/hr)
- `email_engagement.email_engagement_hour` = 0 (target: 5.0/hr)

**Deduplication Mechanism**: Before creating a new alert row, the system checks `public.action_items` for existing unacknowledged unresolved alerts with the same `system_name`, `check_name`, and `alert_severity`. If an matching unresolved alert already exists, a new row is NOT created — instead, the existing alert's `checked_at` timestamp is updated.

**Alert Workflow**:
1. Production tracker evaluates metrics hourly
2. If any metric falls below threshold → check for existing unacknowledged alert
3. If existing alert found → update `checked_at`, skip creating new row
4. If no existing alert → create new action_item row with `alert_severity`, `alert_triggered=true`
5. Alerts remain in critical state until metrics recover and are acknowledged

**Session Reference (Sep 8 2026)**: First observed during current-hour ecosystem analysis — 3 critical alerts fired simultaneously when oliabo_leads.leads_with_email_hour, vera_enricher.vera_throughput, and email_engagement.email_engagement_hour all fell below threshold. Deduplication prevented 3x alert flooding, confirming the mechanism is active and working as designed.

**Pitfalls Avoided**: Without deduplication, the same underlying condition (DeepSeek negative balance — $0.35) would generate 3 separate critical alerts, flooding the alert channel and masking the root cause. The deduplication layer ensures one alert per condition, with clear ownership for investigation.

**Recovery**: Once the root cause is addressed (e.g., DeepSeek balance top-up at platform.deepseek.com/account), metrics recover, and the alert status transitions from critical → healthy on the next tracker run.