#!/bin/bash
# SBOS Harness Escalation Readiness Check
# Run when harness reports FAIL to confirm escalation criteria are met.
# Usage: bash scripts/verify-escalation-readiness.sh
# Requires: psql access to ecosystem_central, HARNESS_STATUS.md on disk.

DB="ecosystem_central"
STATUS_FILE="/home/agents/workspace/plans/HARNESS_STATUS.md"

echo "=== SBOS Escalation Readiness Check ==="
echo ""

# 1. Stale critical tasks (tasks table)
echo "--- Stale Critical Tasks (tasks table) ---"
psql -h /var/run/postgresql -p 5432 -U successbrian -d "$DB" -t -A -c \
  "SELECT COUNT(*) FROM tasks WHERE priority='critical' AND status IN ('pending','in_progress') AND created_at < NOW() - INTERVAL '48 hours';"

# 2. Schema drift check (canonical_tasks)
echo ""
echo "--- Stale Critical Tasks (canonical_tasks) — schema drift ---"
psql -h /var/run/postgresql -p 5432 -U successbrian -d "$DB" -t -A -c \
  "SELECT COUNT(*) FROM canonical_tasks WHERE priority='critical' AND status IN ('pending','in_progress') AND created_at < NOW() - INTERVAL '48 hours';"

# 3. Project status distribution
echo ""
echo "--- Project Status Distribution ---"
psql -h /var/run/postgresql -p 5432 -U successbrian -d "$DB" -t -A -c \
  "SELECT status || ': ' || count(*) FROM projects GROUP BY status ORDER BY status;"

# 4. Gates passed
echo ""
echo "--- Gates Currently Passed ---"
psql -h /var/run/postgresql -p 5432 -U successbrian -d "$DB" -t -A -c \
  "SELECT gate_key || ' = ' || current_value || '/' || threshold FROM money_flow_gates WHERE status='passed';"

# 5. Any gates passed in last 24h?
echo ""
echo "--- Gates Passed in Last 24h ---"
psql -h /var/run/postgresql -p 5432 -U successbrian -d "$DB" -t -A -c \
  "SELECT gate_key || ' = ' || current_value || '/' || threshold FROM money_flow_gates WHERE updated_at > NOW() - INTERVAL '24 hours' AND status='passed';"

# 6. AnythingLLM DB status
echo ""
echo "--- AnythingLLM DB ---"
LLM_DB="/home/successbrian/anything-llm/storage/anythingllm.db"
if [ -f "$LLM_DB" ]; then
  SIZE=$(stat -c%s "$LLM_DB" 2>/dev/null || echo "0")
  echo "Size: $SIZE bytes"
  if [ "$SIZE" -eq 0 ]; then echo "WARNING: DB is 0 bytes — pushes will fail silently"; fi
else
  echo "NOT FOUND"
fi

# 7. HARNESS_STATUS.md line count
echo ""
echo "--- HARNESS_STATUS.md ---"
if [ -f "$STATUS_FILE" ]; then
  LINES=$(wc -l < "$STATUS_FILE")
  echo "Lines: $LINES"
  if [ "$LINES" -gt 10000 ]; then echo "NOTE: Growing unbounded — consider archiving old entries"; fi
else
  echo "NOT FOUND"
fi

echo ""
echo "=== Escalation Criteria ==="
echo "ESCALATE if: FAIL + 30+ stale critical tasks AND 0 gates passed in 24h AND 0 planning AND 0 actions"
echo "STOP diagnosing if: FAIL + 0 actions + 0 planning projects (needs Brian's decision)"
