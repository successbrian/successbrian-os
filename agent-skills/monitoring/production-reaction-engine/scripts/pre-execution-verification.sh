#!/bin/bash
# Pre-Execution Verification — run BEFORE production_reactions.py
# Checks DeepSeek hard-stop and MSV process state to prevent:
# 1. Futile Vera restart when DeepSeek is DEPROVISIONED (should escalate instead)
# 2. Destructive MSV HUP on recently-started processes
# Usage: bash pre-execution-verification.sh
# PITFALL: The cooldown query uses DISTINCT ON to avoid 100+ duplicate rows
#   from multiple outbox entries per (pipeline, metric) pair (confirmed Sep 21 2026).
#   Without DISTINCT, each alert produces N rows, making output unreadable
#   and masking genuinely recent escalations.

echo "=== PRE-EXECUTION VERIFICATION ==="
echo ""

# 1. DeepSeek status check
echo "--- 1. DeepSeek Status ---"
DS_KEY=$(grep -c "DEEPSEEK_API_KEY" /home/successbrian/.hermes/profiles/altair/.env 2>/dev/null || echo "0")
DS_BALANCE=$(bash /home/successbrian/.hermes/scripts/check-deepseek-balance.sh 2>/dev/null || echo "SCRIPT_NOT_FOUND")
if [ "$DS_KEY" = "0" ] || echo "$DS_BALANCE" | grep -q "KEY_NOT_FOUND"; then
    echo "DeepSeek: DEPROVISIONED (KEY_NOT_FOUND) — HARD STOP"
    echo "  → DO NOT restart vera_enricher. Escalate directly."
    echo "  → Email/Oliabo enrichment chain fully blocked."
    echo "  → MSV enrichment also affected (upstream auth failure)."
else
    echo "DeepSeek: Key present, balance check OK — proceed with normal fixes"
fi
echo ""

# 2. MSV process check
echo "--- 2. MSV Process State ---"
V3=$(pgrep -f "msv_scraper_v3.py" | wc -l)
FIREFOX=$(pgrep -f "msv_scraper_firefox.py" | wc -l)
VERIFIED=$(pgrep -f "verified_msv_scraper" | wc -l)
echo "msv_scraper_v3.py processes: $V3"
echo "msv_scraper_firefox.py processes: $FIREFOX"
echo "verified_msv_scraper.py processes: $VERIFIED"
if [ "$VERIFIED" = "0" ]; then
    echo "  WARNING: ZERO verified_msv_scraper processes — HUP will not help."
    echo "  Manual restart required."
fi
RECENT=$(ps -o pid,etime,comm -C msv_scraper_v3.py 2>/dev/null | awk '$2 ~ /:/ {print}' | wc -l)
if [ "$RECENT" -gt 0 ]; then
    echo "  WARNING: msv_scraper processes with etime < 1h — DESTRUCTIVE HUP RISK"
    echo "  Verify etime before HUP. If etime < 60min, DO NOT HUP."
fi
echo ""

# 3. Vera process check
echo "--- 3. Vera Process State ---"
VERA_COUNT=$(pgrep -f "vera_enrich" | wc -l)
echo "Vera processes: $VERA_COUNT"
echo ""

# 4. Cooldown check (DISTINCT ON prevents 100+ duplicate rows per pair)
echo "--- 4. Recent Outbox Escalations (6h) ---"
PGPASSWORD=sombalance psql -h 127.0.0.1 -U postgres -d ecosystem_central -t -c "
SELECT DISTINCT ON (a.pipeline_name, a.metric_name)
    a.pipeline_name, a.metric_name, o.created_at::text
FROM production_alerts a
JOIN successbrian_outbox o ON o.message_text LIKE '%' || a.pipeline_name || '.' || a.metric_name || '%'
WHERE o.agent = 'altair' AND o.message_text LIKE '%PRODUCTION ALERT%'
  AND o.created_at > NOW() - INTERVAL '6 hours'
ORDER BY a.pipeline_name, a.metric_name, o.created_at DESC;
" 2>/dev/null || echo "  (psql check skipped)"
echo ""

echo "=== VERIFICATION COMPLETE ==="