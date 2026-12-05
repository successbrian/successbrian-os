# Late-Cron Cooldown Verification Pattern (Sep 5, 23:50 CDT)

## Context
Dry-run reports "No active alerts to react to" (no unacknowledged unresolved alerts).
Per the decision workflow, must check acknowledged-but-unresolved alerts and apply
the cooldown + root-cause dedup gate before deciding to escalate or go silent.

## Verification queries

### 1. Confirm no unacknowledged unresolved alerts
```bash
cd /home/successbrian/.hermes/scripts
ECOSYSTEM_HOST=100.118.53.47 ECOSYSTEM_USER=successbrian ECOSYSTEM_PASS='Succe55Brian!2026' \
  python3 production_reactions.py --dry-run
```
Expected if all clear: `No active alerts to react to.`

### 2. Query acknowledged-but-unresolved alerts
```sql
SELECT pipeline_name, metric_name, current_value, threshold_value, severity,
       acknowledged, resolved, triggered_at, acknowledged_at
FROM production_alerts
WHERE acknowledged = true AND resolved = false
ORDER BY triggered_at DESC
LIMIT 10;
```
Uses actual column names `pipeline_name` / `metric_name` (NOT `pipeline` / `metric` —
the pre-run script and some references use the short names, which cause
`column "pipeline" does not exist` errors).

### 3. Check outbox for 6h cooldown per (pipeline, metric)
This mirrors `should_escalate_to_brian()` logic:
```sql
SELECT pipeline_name, metric_name,
  (SELECT COUNT(*) FROM successbrian_outbox
   WHERE agent='altair'
     AND message_text LIKE '%' || pipeline_name || '%' || metric_name || '%'
     AND message_text LIKE '%PRODUCTION ALERT%'
     AND created_at > NOW() - INTERVAL '6 hours') AS outbox_matches_last_6h
FROM production_alerts
WHERE acknowledged = true AND resolved = false
  AND triggered_at > '2026-09-05 22:00'
ORDER BY triggered_at DESC;
```
- `outbox_matches = 0` → cooldown expired / never escalated → **True** (escalate candidate)
- `outbox_matches > 0` → cooldown active → **False** (do NOT escalate)

### 4. Check for stale deprecated metrics
```sql
SELECT pipeline_name, metric_name, resolved, triggered_at
FROM production_alerts
WHERE metric_name = 'personal_signups_hourly' AND resolved = false;
```
Empty result = cleanup already applied. If any rows found, resolve them:
```sql
UPDATE production_alerts SET resolved = true, resolved_at = NOW()
WHERE metric_name = 'personal_signups_hourly' AND resolved = false;
```

## Root-cause dedup gate
Even when `should_escalate_to_brian` returns **True** for a metric, suppress escalation
if the root cause was already escalated via a sibling metric within the 6h window.

Example from Sep 5 late cron:
- `msv_pipeline.msv_enrich_throughput` had **0** outbox matches for PRODUCTION ALERT
  (would be True) — BUT root cause is DeepSeek HTTP 401 hard-stop, already escalated
  via `vera_enricher.vera_throughput` at 18:15 CDT (within 6h). → Do NOT escalate.
- `msv_enrich_throughput` HUP was already applied at 19:45 (partial recovery 33→82,
  subsequently degraded to 25). Root cause is upstream, not stale processes. → Do NOT escalate.
- `email_engagement.email_engagement_hour` / `revenue.revenue_hour` /
  `vera_enricher.vera_throughput`: all have outbox matches within 6h.
  → cooldown active, do NOT escalate.

## Decision
If ALL acknowledged-but-unresolved alerts fall into one of these buckets:
1. Direct 6h cooldown active (outbox PRODUCTION ALERT match within 6h)
2. Root-cause dedup (sibling metric escalated same root cause within 6h)
3. Partial-recovery fix already applied + acknowledged (MSV HUP)
4. DeepSeek hard-stop (skip restart_vera_worker per guidance)

→ Respond **[SILENT]**.

No new fixable problem = no action needed.
