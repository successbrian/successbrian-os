#!/bin/bash
# Pipeline Health 9-Point Verification
# Run after every pipeline_health_check cycle to confirm all changes landed.
# Additive: does not modify state, only verifies.

PASS=0; FAIL=0
check() {
  if [ "$2" = "$3" ]; then echo "PASS: $1"; PASS=$((PASS+1));
  else echo "FAIL: $1 (expected '$3', got '$2')"; FAIL=$((FAIL+1)); fi
}

# 1. monitoring_system_health entry has CRITICAL status
RESULT=$(psql -h /var/run/postgresql -U successbrian -d altair -t -A -c "SELECT status FROM monitoring_system_health ORDER BY id DESC LIMIT 1;" 2>/dev/null)
check "MSH latest status" "$RESULT" "CRITICAL"

# 2. MSH latest entry check_name matches current cycle
RESULT=$(psql -h /var/run/postgresql -U successbrian -d altair -t -A -c "SELECT check_name FROM monitoring_system_health ORDER BY id DESC LIMIT 1;" 2>/dev/null)
echo "$RESULT" | grep -q "pipeline_health_check" && echo "PASS: MSH latest is pipeline check" && PASS=$((PASS+1)) || { echo "FAIL: MSH latest not pipeline check"; FAIL=$((FAIL+1)); }

# 3. KB escalation entry exists for meghan-alpha
RESULT=$(psql -h /var/run/postgresql -U successbrian -d altair -t -A -c "SELECT target FROM knowledge_bridge ORDER BY id DESC LIMIT 1;" 2>/dev/null)
check "KB latest target" "$RESULT" "meghan-alpha"

# 4. KB escalation has CRITICAL text
RESULT=$(psql -h /var/run/postgresql -U successbrian -d altair -t -A -c "SELECT message FROM knowledge_bridge ORDER BY id DESC LIMIT 1;" 2>/dev/null)
echo "$RESULT" | grep -q "CRITICAL" && echo "PASS: KB has CRITICAL escalation" && PASS=$((PASS+1)) || { echo "FAIL: KB missing CRITICAL"; FAIL=$((FAIL+1)); }

# 5. Stray a2a-alert NOT in profile dir (only A2A-OUTBOX.md for outgoing)
[ ! -f /home/successbrian/.hermes/profiles/altair/a2a-alert ] && echo "PASS: no stray a2a-alert" && PASS=$((PASS+1)) || { echo "FAIL: stray a2a-alert exists"; FAIL=$((FAIL+1)); }

# 6. A2A-OUTBOX.md has recent timestamp
[ -f /home/successbrian/A2A-OUTBOX.md ] && grep -q "$(date +%Y-%m-%d)" /home/successbrian/A2A-OUTBOX.md && echo "PASS: A2A-OUTBOX has today" && PASS=$((PASS+1)) || { echo "FAIL: A2A-OUTBOX missing today"; FAIL=$((FAIL+1)); }

# 7. Vera enricher process alive
VERA_PID=$(pgrep -f vera_enricher | head -1)
[ -n "$VERA_PID" ] && ps -p "$VERA_PID" >/dev/null 2>&1 && echo "PASS: vera_enricher running (PID $VERA_PID)" && PASS=$((PASS+1)) || { echo "FAIL: vera_enricher dead"; FAIL=$((FAIL+1)); }

# 8. Thatsthem scrapers alive (at least 1)
ALIVE=$(pgrep -f thatsthem_scraper | wc -l)
[ "$ALIVE" -ge 1 ] && echo "PASS: $ALIVE thatsthem scraper(s) running" && PASS=$((PASS+1)) || { echo "FAIL: no thatsthem scrapers"; FAIL=$((FAIL+1)); }

# 9. Velocity aggregator output sanity (all-zero is expected when pipeline dead, but script must run)
python3 /home/successbrian/velocity_aggregator.py --daily >/dev/null 2>&1 && echo "PASS: velocity_aggregator runs" && PASS=$((PASS+1)) || { echo "FAIL: velocity_aggregator broken"; FAIL=$((FAIL+1)); }

echo "---"
echo "Results: $PASS passed, $FAIL failed"
