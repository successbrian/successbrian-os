# Sep 18 [SILENT] Verification Gate — Repeatable Checklist

**Date**: 2026-09-18 ~16:51 CDT
**Result**: [SILENT] — no new fixable problem, no new escalation

## Quick-Reference Verification Steps

When `production_reactions.py --dry-run` returns `No active alerts to react to.`, verify with these checks before reporting [SILENT]:

### 1. Confirm dry-run is genuinely empty
```
python3 /home/successbrian/.hermes/scripts/production_reactions.py --dry-run
```
Expected: `No active alerts to react to.`

### 2. Check production_alerts for unacknowledged-unresolved (the script's authoritative source)
```sql
SELECT COUNT(*) FROM production_alerts WHERE resolved = false AND acknowledged = false;
```
If 0 → all current alerts are acknowledged. This is the binding check the script uses.

### 3. Check 6-hour outbox cooldown
```sql
SELECT message_text, created_at FROM successbrian_outbox
WHERE agent = 'altair'
  AND message_text LIKE '%PRODUCTION ALERT%'
  AND created_at > NOW() - INTERVAL '6 hours'
ORDER BY created_at DESC;
```
If rows exist → still in cooldown for those pipeline+metric pairs.

### 4. Check DeepSeek hard-stop status
```bash
bash /home/successbrian/.hermes/scripts/check-deepseek-balance.sh
```
If `{"error":"KEY_NOT_FOUND"}` → DEPROVISIONED. Blocks email/Oliabo/vera fix chain entirely.

### 5. Note acknowledged-but-still-failing metrics (context only, no action)
```sql
SELECT pipeline_name, metric_name, metric_value, target_value, hour_bucket
FROM production_hourly
WHERE hour_bucket = (SELECT MAX(hour_bucket) FROM production_hourly)
  AND alert_triggered = true
ORDER BY metric_name;
```
These are acknowledged + in cooldown → no reaction engine action. Document for awareness only.

## Decision

- If steps 2–4 confirm: alerts acknowledged, cooldown active, DeepSeek blocked → **[SILENT]**
- Never report "all systems nominal" — report only the verified state and any genuine deltas.

## Sep 18 Context
- 6 metrics with `alert_triggered=true` in latest bucket (revenue_hour, vera_throughput, email_engagement_hour, emails_sent_hour, leads_produced_hour, leads_with_email_hour)
- Revenue alert in cooldown (13:30 CDT, ~3h21m old at verification time)
- DeepSeek DEPROVISIONED (KEY_NOT_FOUND)
- All 6 alerts acknowledged at 15:00 bucket but not re-triggering (already acknowledged)
