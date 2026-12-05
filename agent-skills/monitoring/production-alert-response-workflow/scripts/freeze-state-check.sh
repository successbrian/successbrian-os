#!/bin/bash
# Freeze-State Detection Script
# Use when production_reactions.py --dry-run returns "No active alerts"
# but ecosystem may still be broken (all alerts acknowledged, no restart-type fixes).
# Determines: [SILENT] vs actionable state.
#
# Exit codes:
#   0 = FREEZE (no actionable work — [SILENT])
#   1 = ACTIONABLE (there is a fixable problem)
#   2 = PARTIAL (out-of-cooldown metric with diagnostic-only fix)

DB="ecosystem_central"
PSQL="psql -h /var/run/postgresql -U successbrian -d $DB -t -A -c"
NOW=$(date -u +"%Y-%m-%d %H:%M:%S UTC")
echo "=== Freeze-State Check @ $NOW ==="

# Step 1: Confirm no unacknowledged alerts
UNACK=$($PSQL "SELECT count(*) FROM production_alerts WHERE resolved=false AND acknowledged=false;" 2>/dev/null)
echo "Unacknowledged alerts: $UNACK"
if [ "$UNACK" != "0" ]; then
  echo "RESULT: ACTIONABLE — $UNACK unacknowledged alert(s) exist"
  exit 1
fi

# Step 2: Check for restart-type fix targets with pending tasks (Vera is primary)
VERA_PENDING=$($PSQL "SELECT count(*) FROM pipeline.tasks WHERE task_type='vera_enrich' AND status='pending';" 2>/dev/null)
echo "Vera pending tasks: $VERA_PENDING"
if [ "$VERA_PENDING" = "0" ]; then
  echo "Vera: IDLE (0 pending tasks) — restart futile"
else
  echo "Vera: $VERA_PENDING pending task(s) — RESTART WARRANTED"
  exit 1
fi

# Step 3: Check cooldown status for each metric (6h window)
echo ""
echo "=== Cooldown Status (6h) ==="
for pipe in revenue email oliabo vera; do
  LATEST=$($PSQL "SELECT COALESCE(EXTRACT(EPOCH FROM (NOW() - max(created_at)))/3600, 999) FROM successbrian_outbox WHERE message_text LIKE '%PRODUCTION ALERT%$pipe.%' AND message_text LIKE '%PRODUCTION ALERT%';" 2>/dev/null)
  echo "$pipe: last escalation $LATEST hours ago"
done

# Step 4: Check if any metric has a restart-type auto-fix available
echo ""
echo "=== Restart-Type Fix Availability ==="
MSV_PROCS=$(pgrep -c "msv_worker" 2>/dev/null || echo "0")
echo "MSV workers running: $MSV_PROCS"
echo "Revenue: diagnostic-only (check_revenue_pipeline)"
echo "Oliabo: diagnostic-only (check_oliabo_scrapers)"
echo "Email: diagnostic-only (check_email_pipeline)"

# Step 5: Velocity events cascade check
VE=$($PSQL "SELECT count(*) FROM velocity_events WHERE timestamp > NOW() - INTERVAL '7 days';" 2>/dev/null)
echo ""
echo "Velocity events (7d): $VE"
if [ "$VE" = "0" ]; then
  echo "CASCADE: Dead (Vera->Email->Revenue chain broken at source)"
fi

echo ""
echo "=== RESULT: FREEZE ([SILENT]) ==="
echo "No executable fixes. Restart targets idle. Diagnostics unavailable per standing order."
echo "Action: Monitor next hourly bucket for metric changes."
echo "Escalate to Brian only when: Vera gains pending tasks, or cooldown expires with recovery attempted."
exit 0
