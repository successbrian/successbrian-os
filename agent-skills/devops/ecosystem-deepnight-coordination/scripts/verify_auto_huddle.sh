#!/bin/bash
# Quick verification that auto_huddle.py is operational.
# Run: bash scripts/verify_auto_huddle.sh
set -e

SCRIPT="/home/successbrian/scripts/auto_huddle.py"
DB="/home/successbrian/ecosystem_central.db"
ENV="/home/successbrian/.hermes/.env"

echo "=== auto_huddle.py verification ==="

# 1. Script exists and is executable
test -x "$SCRIPT" && echo "[PASS] Script exists and executable" || { echo "[FAIL] $SCRIPT missing or not executable"; exit 1; }

# 2. Python syntax check
python3 -m py_compile "$SCRIPT" && echo "[PASS] Python syntax OK" || { echo "[FAIL] Syntax error"; exit 1; }

# 3. API key available
grep -q "DEEPSEEK_API_KEY=" "$ENV" && echo "[PASS] API key in .env" || { echo "[FAIL] No API key"; exit 1; }

# 4. Database tables exist
for table in huddle_sessions huddle_messages huddle_agreements huddle_vps; do
    sqlite3 "$DB" "SELECT 1 FROM $table LIMIT 1" > /dev/null 2>&1 && echo "[PASS] Table $table exists" || echo "[WARN] Table $table missing"
done

# 5. Active VPs
count=$(sqlite3 "$DB" "SELECT COUNT(*) FROM huddle_vps WHERE active = 1;")
echo "[INFO] Active VPs: $count"
test "$count" -ge 1 && echo "[PASS] At least 1 active VP" || echo "[WARN] No active VPs"

# 6. Cron job installed
crontab -l 2>/dev/null | grep -q "auto_huddle.py" && echo "[PASS] Cron job installed" || echo "[WARN] Cron job not found"

echo "=== Verification complete ==="
