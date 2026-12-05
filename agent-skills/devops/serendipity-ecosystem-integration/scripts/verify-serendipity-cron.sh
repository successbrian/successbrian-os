#!/bin/bash
# Verify serendipity pipeline cron entries exist.
# Exits 0 if all present, 1 if any missing.
# Usage: bash scripts/verify-serendipity-cron.sh

echo "=== Serendipity Pipeline Cron Verification ==="
echo "Date: $(date)"
echo ""

MISSING=0

# Check scheduler cron (every 4 hours)
if crontab -l 2>/dev/null | grep -q "serendipity_scheduler.py"; then
    echo "✅ serendipity_scheduler.py (4h) — PRESENT"
else
    echo "❌ serendipity_scheduler.py (4h) — MISSING"
    echo "   Fix: crontab -l | { cat; echo '0 */4 * * * cd /home/successbrian/scripts && python3 serendipity_scheduler.py >> /home/successbrian/logs/serendipity_scheduler.log 2>&1'; } | crontab -"
    MISSING=1
fi

# Check integration cron (every 2 hours)
if crontab -l 2>/dev/null | grep -q "ecosystem_integration.py process"; then
    echo "✅ ecosystem_integration.py process (2h) — PRESENT"
else
    echo "❌ ecosystem_integration.py process (2h) — MISSING"
    echo "   Fix: crontab -l | { cat; echo '0 */2 * * * cd /home/successbrian && python3 scripts/ecosystem_integration.py process >> /home/successbrian/logs/serendipity-integration.log 2>&1'; } | crontab -"
    MISSING=1
fi

echo ""
if [ $MISSING -eq 0 ]; then
    echo "RESULT: All serendipity cron entries present."
    exit 0
else
    echo "RESULT: MISSING cron entries — pipeline dormant! Apply fixes above."
    exit 1
fi
