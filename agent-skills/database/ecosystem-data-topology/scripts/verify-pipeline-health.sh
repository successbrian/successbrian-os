#!/bin/bash
# verify-pipeline-health.sh — Verify pipeline health check writes
# Usage: bash scripts/verify-pipeline-health.sh; exit 0 = all passed.
set -e
FAIL=0

echo "=== Pipeline Health Check Verification ==="

# 1. Monitoring entries (8 expected)
COUNT=$(psql -h /var/run/postgresql -U successbrian -d altair -t -A -c "SELECT COUNT(*) FROM public.monitoring_system_health WHERE check_name IN ('velocity_aggregator_daily','monitoring_staleness','production_hourly','pipeline_throughput','pipeline_health_cron','vera_enricher','thatsthem_scraper','velocity_events') AND checked_at >= NOW() - INTERVAL '10 minutes';" 2>/dev/null || echo "0")
[ "$COUNT" = "8" ] && echo "PASS: 8 monitoring entries" || { echo "FAIL: monitoring entries (got $COUNT)"; FAIL=1; }

# 2. Critical entries (4 expected)
CRIT=$(psql -h /var/run/postgresql -U successbrian -d altair -t -A -c "SELECT COUNT(*) FROM public.monitoring_system_health WHERE status='CRITICAL' AND checked_at >= NOW() - INTERVAL '10 minutes';" 2>/dev/null || echo "0")
[ "$CRIT" = "4" ] && echo "PASS: 4 CRITICAL entries" || { echo "FAIL: critical entries (got $CRIT)"; FAIL=1; }

# 3. A2A escalation
A2A=$(psql -h /var/run/postgresql -U successbrian -d ecosystem_central -t -A -c "SELECT COUNT(*) FROM altair.a2a_messages WHERE target='meghan-alpha' AND urgency='critical' AND created_at >= NOW() - INTERVAL '10 minutes';" 2>/dev/null || echo "0")
[ "$A2A" = "1" ] && echo "PASS: A2A escalation" || { echo "FAIL: A2A escalation (got $A2A)"; FAIL=1; }

# 4. Knowledge bridge
KB=$(psql -h /var/run/postgresql -U successbrian -d altair -t -A -c "SELECT COUNT(*) FROM public.knowledge_bridge WHERE target='meghan-alpha' AND source='altair' AND created_at >= NOW() - INTERVAL '10 minutes';" 2>/dev/null || echo "0")
[ "$KB" = "1" ] && echo "PASS: Knowledge bridge" || { echo "FAIL: knowledge bridge (got $KB)"; FAIL=1; }

# 5. Daily note
[ -s /home/successbrian/memory/$(date +%Y-%m-%d).md ] && echo "PASS: Daily note" || { echo "FAIL: daily note"; FAIL=1; }

# 6. a2a-alert markers
ACTUAL=$(cat /home/successbrian/.a2a-alert 2>/dev/null || echo "")
for m in "PIPELINE HEALTH" "Revenue DEAD" "Velocity" "MSV enrich" "Pipeline cron" "Vera enricher"; do
  echo "$ACTUAL" | grep -q "$m" || { echo "FAIL: a2a-alert missing: $m"; FAIL=1; break; }
done
[ $FAIL -eq 0 ] || [ ! "$ACTUAL" = "alert" ] && echo "PASS: a2a-alert"

echo ""; [ $FAIL -eq 0 ] && echo "ALL PASSED" && exit 0 || echo "FAILURES DETECTED" && exit 1