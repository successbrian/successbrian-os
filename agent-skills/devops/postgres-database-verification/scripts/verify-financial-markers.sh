#!/usr/bin/env bash
# verify-financial-markers.sh — Verify SBOS financial market marker pipeline data quality
# Usage: bash scripts/verify-financial-markers.sh [DATE]
# If DATE omitted, checks CURRENT_DATE in America/Chicago (CDT-5).
#
# Covers: market_markers table in ecosystem_central — duplicate check, NULL check,
# constraint status, freshness, and per-type breakdown.

DB="${FINANCIAL_DB:-ecosystem_central}"
PSQL="psql -h localhost -p 5432 -U successbrian -d $DB -tAc"

TARGET_DATE="${1:-$(date -d 'now -5 hours' +%Y-%m-%d)}"
echo "=== Financial Marker Verification ==="
echo "Target date: $TARGET_DATE  |  DB: $DB  |  $(date -Iseconds)"
echo ""

echo "-- 1. Unique constraint status --"
$PSQL "SELECT conname, contype FROM pg_constraint WHERE conrelid='public.market_markers'::regclass AND conname='uk_marker_digest';"
echo ""

echo "-- 2. Marker count by type (today) --"
$PSQL "SELECT marker_type, COUNT(*) FROM public.market_markers WHERE marker_date='$TARGET_DATE' GROUP BY marker_type ORDER BY marker_type;"
echo ""

echo "-- 3. Duplicate check (should return 0 rows) --"
$PSQL "SELECT marker_date, symbol, marker_type, marker_name, COUNT(*) AS copies FROM public.market_markers WHERE marker_date='$TARGET_DATE' GROUP BY marker_date, symbol, marker_type, marker_name HAVING COUNT(*) > 1 ORDER BY copies DESC;"
echo ""

echo "-- 4. NULL check in critical fields (should return 0) --"
$PSQL "SELECT COUNT(*) FROM public.market_markers WHERE marker_date='$TARGET_DATE' AND (value IS NULL OR value_text IS NULL OR direction IS NULL OR source IS NULL);"
echo ""

echo "-- 5. Freshness (records created in last 24h) --"
$PSQL "SELECT COUNT(*) FROM public.market_markers WHERE marker_date='$TARGET_DATE' AND created_at > NOW() - INTERVAL '24 hours';"
echo ""

echo "-- 6. Total unique vs total (should match) --"
$PSQL "SELECT 'unique=' || COUNT(DISTINCT (marker_date, symbol, marker_type, marker_name)) || ', total=' || COUNT(*) FROM public.market_markers WHERE marker_date='$TARGET_DATE';"
echo ""

echo "-- 7. Fear & Greed + BTC dominance (key markers) --"
$PSQL "SELECT marker_name, value_text, direction FROM public.market_markers WHERE marker_date='$TARGET_DATE' AND marker_name IN ('fear_greed_index', 'market_cap_dominance') ORDER BY marker_name, created_at DESC LIMIT 10;"
echo ""

echo "=== Verification complete ==="