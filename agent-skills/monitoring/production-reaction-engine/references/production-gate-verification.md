# Production Gate Verification Pattern

## Purpose
Consolidated 6-step verification gate for determining `[SILENT]` vs actionable reaction in cron runs. Encapsulated in `scripts/production_gate_verify.sh` for use when `execute_code` is unavailable.

## When to use
- Cron runs where `production_reactions.py --dry-run` returns "No active alerts to react to"
- Any run where you need to verify no actionable fix exists before responding `[SILENT]`
- Follow-up runs after a fix was applied to confirm no NEW problem emerged

## The 6 steps (also in production_gate_verify.sh)

### Step 1: Dry-run
```bash
python3 /home/successbrian/.hermes/scripts/production_reactions.py --dry-run
```
**Key**: Empty dry-run does NOT mean no alerts. Monitoring cron acknowledges every 15 min (:15, :30, :45), masking recently-triggered alerts.

### Step 2: Distinct alert pairs
```sql
SELECT DISTINCT ON (pipeline_name, metric_name)
    pipeline_name, metric_name, severity, triggered_at
FROM production_alerts
WHERE acknowledged = true AND resolved = false
ORDER BY pipeline_name, metric_name, triggered_at DESC;
```
Collapse to one row per (pipeline, metric) — don't iterate hundreds of historical refires.

### Step 3: 6h cooldown per pair
```sql
SELECT COUNT(*) FROM successbrian_outbox
WHERE message_text LIKE '%{pipeline}%{metric}%'
  AND message_text LIKE '%PRODUCTION ALERT%{pipeline}.{metric}%'
  AND created_at >= NOW() - INTERVAL '6 hours'
  AND message_text NOT LIKE '%DeepSeek%';
```
**Pitfall**: Always exclude DeepSeek broadcasts with `NOT LIKE '%DeepSeek%'` — they cause false cooldown hits (see `references/cooldown-false-positive-pitfall.md`).

### Step 4: DeepSeek hard-stop status
```bash
bash /home/successbrian/.hermes/scripts/check-deepseek-balance.sh
```
Three states (all are hard stops):
- **DEPROVISIONED** (`KEY_NOT_FOUND` or `DEEPSEEK_STATUS=DEPROVISIONED`): No API key/billing account. ALL DeepSeek-funded enrichment halts. Manual provisioning required.
- **Negative balance** (−$0.35): Account exists, needs top-up.
- **HTTP 401/402**: Key invalid/expired (401) or balance insufficient (402).

**DeepSeek-dependent metrics**: vera_enricher.vera_throughput, email_engagement.*, msv_pipeline.msv_enrich_throughput, oliabo_leads.leads_with_email_hour.

**Profile mismatch pitfall**: `check-deepseek-balance.sh` hardcodes `real-estate-lead/.env` — verify active profile's `.env` separately with `grep -q` (never print key).

### Step 5: Stale-recovery check
```sql
SELECT metric_value, target_value, alert_triggered, hour_bucket
FROM production_hourly
WHERE pipeline_name = '{pipeline}' AND metric_name = '{metric}'
ORDER BY hour_bucket DESC LIMIT 1;
```
If `alert_triggered = false` in latest bucket → metric self-corrected → STALE → do NOT escalate.
Column names: `metric_value` (observed), `target_value` (threshold), `hour_bucket`, `alert_triggered`.

### Step 6: Root-cause dedup
Check if any sibling metric in the same root-cause group has a PRODUCTION ALERT entry within 6h (excluding DeepSeek broadcast):
- **DeepSeek group**: vera_enricher.vera_throughput, email_engagement.*, oliabo_leads.leads_with_email_hour, msv_pipeline.msv_enrich_throughput
- **Revenue group**: revenue.revenue_hour, revenue.revenue_day, revenue.deals_sold_24h, revenue.flip_deals_24h

If a sibling is in cooldown covering the same root cause → BLOCKED → [SILENT].

## Decision matrix

| Condition | Decision |
|-----------|----------|
| Cooldown active | SILENT |
| DeepSeek hard-stop active + DeepSeek-dependent metric | SILENT (or ESCALATE_MANUAL if cooldown expired and no sibling covers root cause) |
| alert_triggered=false in latest bucket | SILENT (stale) |
| Diagnostic-only fix + live failure | SILENT (no auto-fix can repair) |
| Cooldown expired + real fix available + live failure + no root-cause block | ACT |
| All metrics in DeepSeek group have hard-stop | SILENT (confirmed Sep 16 pattern) |

## Script usage
```bash
# In cron context where execute_code is blocked:
bash /home/successbrian/.hermes/profiles/altair/skills/monitoring/production-reaction-engine/scripts/production_gate_verify.sh ecosystem_central
```

Output: per-metric decision matrix + final ACT/SILENT recommendation.

## Notes
- The script uses `psql` and `bash` only — no Python toolchain required for the gate logic itself (only the dry-run step invokes python3).
- DeepSeek status check reads `check-deepseek-balance.sh` output which may use a different profile's `.env` — verify active profile separately if DeepSeek-dependent metrics are candidates for escalation.
- When `DEEPSEEK_STATUS != AVAILABLE` for DeepSeek-dependent metrics with EXPIRED cooldown, the script outputs `ESCALATE_MANUAL` — per hard-stop procedure, escalate to Brian with manual review guidance (specify the exact hard-stop state: DEPROVISIONED / NEGATIVE / AUTH_FAILURE).
