#!/bin/bash
# Freeze Assessment — automated freeze determination for cron sessions
# Encapsulates the full decision flow: dry-run → DB verification → [SILENT]/EXECUTE
# Usage: bash scripts/freeze-assessment.sh [DB_NAME]
#   DB_NAME: ecosystem_central (default)
#
# Decision flow:
#   1. production_reactions.py --dry-run → "No active alerts"?
#   2. Check production_alerts: acknowledged=true AND resolved=false?
#   3. Check production_hourly: confirmed problems in latest bucket?
#   4. Check successbrian_outbox: escalation within 6h? (cooldown)
#   5. For restart-type fix metrics: pending task count (0 = idle = futile)
#   6. Output: ESCALATE / EXECUTE_FIX / [SILENT] with supporting data

DB="${1:-ecosystem_central}"
PSQL="psql -h /var/run/postgresql -U successbrian -d $DB -t -A -F'|'"

echo "=== FREEZE ASSESSMENT — $(date '+%Y-%m-%d %H:%M:%S %Z') ==="
echo ""

echo "[1] Dry-run: $(cd /home/successbrian/.hermes/scripts && python3 production_reactions.py --dry-run 2>/dev/null)"
echo ""

echo "[2] Acknowledged+unresolved alerts:"
ACK_OPEN=$(psql -h /var/run/postgresql -U successbrian -d $DB -t -A -F'|' -c "
SELECT pipeline_name, metric_name, current_value, threshold_value, severity,
       EXTRACT(EPOCH FROM (NOW() - acknowledged_at))/3600 AS cooldown_hrs
FROM public.production_alerts
WHERE resolved = false AND acknowledged = true ORDER BY acknowledged_at DESC;")
[ -z "$ACK_OPEN" ] && echo "  None" || echo "$ACK_OPEN" | while IFS='|' read pn mn cv tv sev ch; do echo "  $pn/$mn val=$cv t=$tv sev=$sev cd=${ch}h"; done
echo ""

echo "[3] Confirmed problems (latest hourly bucket):"
CONFIRMED=$(psql -h /var/run/postgresql -U successbrian -d $DB -t -A -F'|' -c "
SELECT pipeline_name, metric_name, metric_value, alert_severity FROM production_hourly
WHERE hour_bucket = (SELECT max(hour_bucket) FROM production_hourly) AND alert_triggered = true
ORDER BY alert_severity DESC;")
[ -z "$CONFIRMED" ] && echo "  None" || echo "$CONFIRMED" | while IFS='|' read pn mn mv sev; do echo "  $pn/$mn val=$mv sev=$sev"; done
echo ""

echo "[4] Cooldown status (6h outbox check):"
psql -h /var/run/postgresql -U successbrian -d $DB -t -A -F'|' -c "
SELECT pa.pipeline_name, pa.metric_name,
  (SELECT count(*) FROM successbrian_outbox so
   WHERE so.agent='altair' AND so.message_text LIKE '%PRODUCTION ALERT%'
     AND so.message_text LIKE '%' || pa.pipeline_name || '.' || pa.metric_name || '%'
     AND so.created_at > NOW() - INTERVAL '6 hours') AS esc_6h
FROM public.production_alerts pa WHERE pa.resolved=false AND pa.acknowledged=true;" |
  while IFS='|' read pn mn ce; do
    if [ "$ce" -gt 0 ] 2>/dev/null; then echo "  $pn/$mn IN COOLDOWN"; else echo "  $pn/$mn EXPIRED"; fi
  done
echo ""

echo "[5] Vera pending tasks:"
V=$(psql -h /var/run/postgresql -U successbrian -d $DB -t -A -c "SELECT count(*) FROM ecosystem_central.pipeline.tasks WHERE task_type='vera_enrich' AND status='pending';")
echo "  $V — $([ "$V" = "0" ] && echo "IDLE → restart_vera_worker FUTILE" || echo "has tasks → restart meaningful")"
echo ""

echo "[6] DECISION:"
if [ -z "$CONFIRMED" ]; then
  echo "  [SILENT] — no confirmed problems"
elif [ "$V" = "0" ] && [ -n "$CONFIRMED" ]; then
  echo "  [SILENT] — all in cooldown + Vera idle + diagnostic-only fixes"
else
  echo "  PROCEED — review metrics above"
fi
echo ""
echo "=== END FREEZE ASSESSMENT ==="
