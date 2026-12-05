# Sep 11 2026 — Full Verification Gate with Stale-Alert and Profile-Mismatch Findings

## Session context
Cron run of `production_reactions.py` on 2026-09-11 (~10:44 CDT). Pre-run script reported 5 alerts; actual `--dry-run` surfaced 15 (many are duplicate refires / stale debt).

## Workflow executed
1. `python3 ~/.hermes/scripts/production_reactions.py --dry-run` — authoritative candidate list
2. `python3 ~/.hermes/scripts/production_reactions.py` — executed fixes/escalations
3. Live DB verification: `production_alerts`, `successbrian_outbox`, `production_hourly`
4. DeepSeek status verification for BOTH the script-configured profile and the active altair profile

## Key findings

### 1. DeepSeek profile-mismatch pitfall (CONFIRMED)
`check-deepseek-balance.sh` hardcodes `/home/successbrian/.hermes/profiles/real-estate-lead/.env`. It does NOT read altair's `.env`.

- Script result: `{"error":"KEY_NOT_FOUND"}` (reads real-estate-lead)
- Direct altair check: `grep -q DEEPSEEK_API_KEY /home/successbrian/.hermes/profiles/altair/.env` → KEY NOT FOUND
- Result: DeepSeek is **DEPROVISIONED** for the altair profile — no API key configured anywhere relevant.

**Rule:** Never trust `check-deepseek-balance.sh` output alone for the altair profile. Verify the active profile's `.env` directly with `grep -q` (never print the key). If both lack the key, treat as DEPROVISIONED hard-stop.

### 2. Stale `alert_triggered = false` gate (CONFIRMED)
Latest `production_hourly` bucket (2026-09-11 10:00 CDT) showed:

| Metric | metric_value | target | alert_triggered |
|---|---|---|---|
| revenue.deals_sold_24h | 0.0 | 1.0 | **false** |
| revenue.revenue_day | 0.0 | 164.0 | **false** |
| revenue.revenue_hour | 0.0 | 6.85 | true |
| vera_enricher.vera_throughput | 0.0 | 100.0 | true |
| email_engagement.email_engagement_hour | 0.0 | 5.0 | true |
| email_engagement.emails_sent_hour | 0.0 | 100.0 | true |
| oliabo_leads.leads_with_email_hour | 0.0 | 40.0 | true |
| oliabo_leads.leads_produced_hour | 0.0 | 45.0 | true |

**Finding:** `revenue.deals_sold_24h` and `revenue.revenue_day` were escalated by the script despite `alert_triggered = false` in the latest bucket. These are stale monitoring / daily-tracker issues, NOT genuine active alerts. The script does not check `alert_triggered` before escalating.

**Rule:** Before treating a metric as a genuine new escalation, cross-check `production_hourly` latest bucket. If `alert_triggered = false`, suppress — it is a monitoring artifact, not a live failure.

### 3. Root-cause dedup not implemented by script (CONFIRMED)
The script escalated BOTH `revenue.deals_sold_24h` AND `revenue.revenue_day` at 10:44:52, even though `revenue.revenue_hour` was already escalated at 10:30:13 (within 6h cooldown).

**Rule:** The script only implements per-metric 6h cooldown, NOT cross-metric root-cause dedup. Always manually apply the dedup gate: `revenue.*` siblings share the zero-revenue root cause. One escalation covers all.

### 4. Ineffective HUP under DeepSeek hard-stop (CONFIRMED)
`restart_vera_worker()` sent HUP to PID 61400 despite DeepSeek being DEPROVISIONED. The process is blocked by the upstream provider state — restart churn is useless.

**Rule:** Skip `restart_vera_worker()` entirely when DeepSeek is DEPROVISIONED / negative balance / HTTP 401/402.

### 5. Stale alert debt confirmed
`production_alerts` contained 309 rows for `personal_signups_*` metrics that were REMOVED from `production_targets` (deprecated Sep 5 2026). The script still processed these stale rows.

**Rule:** When a metric is deprecated, resolve stale `production_alerts` rows (SET resolved=true) AND strip the `reactions` dict entry. Alert debt otherwise re-triggers on every run.

## Final decision
All gates blocked escalation:
- DeepSeek DEPROVISIONED hard-stop (blocks all DeepSeek-dependent fixes)
- Root-cause dedup (revenue_hour already escalated within 6h)
- Stale-recovery (deals_sold_24h, revenue_day have alert_triggered=false)
- No new fixable problem exists

**Correct response: `[SILENT]`**

## SQL probes used
```sql
-- Active unacknowledged alerts
SELECT pipeline_name, metric_name, current_value, threshold_value, triggered_at
FROM production_alerts WHERE resolved = false AND acknowledged = false;

-- Acknowledged-but-unresolved (alert debt)
SELECT pipeline_name, metric_name, current_value, threshold_value, triggered_at
FROM production_alerts WHERE resolved = false AND acknowledged = true;

-- Latest bucket per metric (stale-recovery gate)
SELECT DISTINCT ON (pipeline_name, metric_name)
  pipeline_name, metric_name, metric_value, target_value, alert_triggered, hour_bucket
FROM production_hourly
ORDER BY pipeline_name, metric_name, hour_bucket DESC;

-- 6h cooldown (mimics should_escalate_to_brian)
SELECT COUNT(*) FROM successbrian_outbox
WHERE created_at > NOW() - INTERVAL '6 hours'
  AND message_text LIKE '%PRODUCTION ALERT%revenue.revenue_hour%';
```
