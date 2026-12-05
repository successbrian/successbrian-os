#!/bin/bash
# SBOS Financial Pipeline Verification
# Usage: bash verify-financial-pipeline.sh [PGPASSWORD]
# Verifies market markers, unified report, and data freshness after any pipeline run.

# DB password: pass as $1, or set PGPASSWORD in the environment. Never a literal here.
if [ -n "${1:-}" ]; then export PGPASSWORD="$1"; fi
DB="ecosystem_central"
USER="successbrian"
HOST="localhost"

echo "=== SBOS Financial Pipeline Verification ==="
echo ""

# 1. Marker counts today
echo "1. Marker counts (today):"
psql -h "$HOST" -U "$USER" -d "$DB" -c "SELECT marker_type, COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE GROUP BY marker_type ORDER BY marker_type;"

# 2. Freshness check
echo ""
echo "2. Fresh markers (last hour):"
psql -h "$HOST" -U "$USER" -d "$DB" -t -A -c "SELECT COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE AND created_at > NOW() - INTERVAL '1 hour';"

# 3. Key markers present?
echo ""
echo "3. Key markers (Fear & Greed, BTC dominance):"
psql -h "$HOST" -U "$USER" -d "$DB" -c "SELECT marker_name, value_text, direction FROM public.market_markers WHERE marker_date = CURRENT_DATE AND marker_name IN ('fear_greed_index', 'market_cap_dominance') ORDER BY created_at DESC LIMIT 6;"

# 4. Unified report exists?
echo ""
echo "4. Unified report:"
REPORT="/home/successbrian/here-now/financial/unified-financial-report-$(date +%Y-%m-%d).md"
if [ -f "$REPORT" ]; then
    echo "  [PASS] $REPORT exists ($(wc -l < "$REPORT") lines)"
    grep -q "Fear & Greed" "$REPORT" && echo "  [PASS] Contains Fear & Greed" || echo "  [WARN] Missing Fear & Greed"
    grep -q "Strategy Registry" "$REPORT" && echo "  [PASS] Contains Strategy Registry" || echo "  [WARN] Missing Strategy Registry"
else
    echo "  [FAIL] Report missing: $REPORT"
fi

# 5. Duplicate check (marker table constraint issue)
echo ""
echo "5. Duplicate check:"
TOTAL=$(psql -h "$HOST" -U "$USER" -d "$DB" -t -A -c "SELECT COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE;")
UNIQUE=$(psql -h "$HOST" -U "$USER" -d "$DB" -t -A -c "SELECT COUNT(DISTINCT (marker_date, symbol, marker_type, marker_name)) FROM public.market_markers WHERE marker_date = CURRENT_DATE;")
echo "  Total rows: $TOTAL | Unique combinations: $UNIQUE | Duplicates: $((TOTAL - UNIQUE))"
if [ "$TOTAL" -ne "$UNIQUE" ]; then
    echo "  [WARN] Duplicate markers detected — table lacks unique constraint (see skill: sbos-financial-market-data)"
fi

echo ""
echo "=== VERIFICATION COMPLETE ==="
