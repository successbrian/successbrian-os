#!/bin/bash
# Serendipity Pipeline Health Check
# Run when integration reports 0 digs or pipeline seems dormant.
# Exit codes: 0=healthy, 1=extractor broken, 2=idle, 3=dormant
set -e

DB_HOST="127.0.0.1"
DB_PORT="5432"
DB_NAME="ecosystem_central"
DB_USER="successbrian"
DB_PASS="Mem0ry_Wr1t3!2026"
PSQL="PGPASSWORD=$DB_PASS psql -h $DB_HOST -p $DB_PORT -U $DB_USER -d $DB_NAME -t -A"

echo "=== Serendipity Pipeline Health Check ==="
echo ""

# 1. Untracked SearXNG results (should be 0 if extractor working)
UNPROCESSED=$($PSQL -c "SELECT COUNT(*) FROM pipeline.searxng_results r LEFT JOIN altair.searxng_side_finding_tracking t ON r.id = t.searxng_result_id WHERE t.searxng_result_id IS NULL;" 2>/dev/null || echo "CONN_ERROR")
echo "[1] Unprocessed SearXNG results: $UNPROCESSED"

# 2. Capture status
echo "[2] Capture status:"
$PSQL -c "SELECT status || ': ' || COUNT(*) FROM altair.serendipity_captures GROUP BY status;" 2>/dev/null || echo "CONN_ERROR"

# 3. Dig status
echo "[3] Dig status:"
$PSQL -c "SELECT status || ': ' || COUNT(*) FROM altair.mini_deep_digs GROUP BY status;" 2>/dev/null || echo "CONN_ERROR"

# 4. Timestamps
echo "[4] Newest capture: $($PSQL -c "SELECT MAX(created_at) FROM altair.serendipity_captures;" 2>/dev/null || echo CONN_ERROR)"
echo "[5] Newest dig: $($PSQL -c "SELECT MAX(completed_at) FROM altair.mini_deep_digs;" 2>/dev/null || echo CONN_ERROR)"
echo "[6] Newest SR result: $($PSQL -c "SELECT MAX(scraped_at) FROM pipeline.searxng_results;" 2>/dev/null || echo CONN_ERROR)"

# 7. Extractor log
echo "[7] Extractor log:"
NO_UNPROC=$(grep -c "No unprocessed results" /home/successbrian/logs/serendipity_extractor.log 2>/dev/null || echo 0)
LLM_ERR=$(grep -c "LLM extraction" /home/successbrian/logs/serendipity_extractor.log 2>/dev/null || echo 0)
echo "    No unprocessed: $NO_UNPROC, LLM errors: $LLM_ERR"

# 8. Integration activity
echo "[8] Recent integration: $($PSQL -c "SELECT subject, created_at FROM altair.knowledge_bridge WHERE subject LIKE 'serendipity_integration_summary' ORDER BY created_at DESC LIMIT 3;" 2>/dev/null || echo CONN_ERROR)"

# 9. Stuck tasks
echo "[9] Stuck serendipity_intel tasks: $($PSQL -c "SELECT COUNT(*) FROM public.tasks WHERE entity_type='serendipity_intel' AND status='pending';" 2>/dev/null || echo CONN_ERROR)"

# Verdict
echo ""
echo "=== VERDICT ==="
if [ "$UNPROCESSED" = "CONN_ERROR" ]; then echo "DB CONNECTION FAILURE"; exit 1
elif [ "$UNPROCESSED" != "0" ] && [ -n "$UNPROCESSED" ]; then echo "EXTRACTOR BROKEN — $UNPROCESSED untracked"; exit 1
elif [ -n "$NEWEST_CAPTURE" ]; then echo "Idle (24h window filter)"; exit 2
else echo "Dormant — seed queries + force extractor"; exit 3
fi
