#!/usr/bin/env bash
# verify_backfill.sh — One-command ground-truth verification for DealsDesk canonical hash backfill
# Exits 0 if caught up (unindexed = 0), exits 1 if unindexed listings remain.
# Usage: bash scripts/verify_backfill.sh

set -euo pipefail

DB_HOST="localhost"
DB_USER="successbrian"
DB_NAME="ecosystem_central"

echo "=== DealsDesk Canonical Hash Backfill Verification ==="
echo "DB: $DB_HOST/$DB_NAME as $DB_USER"
echo ""

# 1. Verify all four tables exist
echo "[1/4] Checking required tables exist..."
TABLES=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -c "
    SELECT string_agg(tablename, ', ') 
    FROM pg_tables 
    WHERE schemaname='public' 
      AND tablename IN ('listing_hash_index','products','builds','build_components')
    ORDER BY tablename;
")
if [[ "$TABLES" != *"listing_hash_index"* ]] || [[ "$TABLES" != *"products"* ]] || [[ "$TABLES" != *"builds"* ]] || [[ "$TABLES" != *"build_components"* ]]; then
    echo "  FAIL: Missing required tables. Found: $TABLES"
    exit 1
fi
echo "  OK: All 4 tables present ($TABLES)"

# 2. Count unindexed listings
echo "[2/4] Counting unindexed listings..."
UNINDEXED=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -c "
    SELECT COUNT(*) 
    FROM marketplace_listings ml 
    LEFT JOIN listing_hash_index lhi ON ml.id = lhi.listing_id 
    WHERE lhi.listing_id IS NULL AND ml.title IS NOT NULL;
" | xargs)
TOTAL=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -c "
    SELECT COUNT(*) FROM marketplace_listings;
" | xargs)
echo "  Unindexed: $UNINDEXED / Total: $TOTAL"

# 3. Check recent parsed_at activity (5 min window)
echo "[3/4] Checking recent parsed_at activity (5-min window)..."
RECENT=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -c "
    SELECT COUNT(*), MAX(parsed_at) 
    FROM listing_hash_index 
    WHERE parsed_at >= now() - interval '5 minutes';
" | xargs)
echo "  Recent: $RECENT"

# 4. Final verdict
echo "[4/4] Final verdict..."
if [[ "$UNINDEXED" -eq 0 ]]; then
    echo "  ✓ CAUGHT UP — All $TOTAL listings indexed"
    exit 0
else
    echo "  ✗ UNINDEXED REMAIN — $UNINDEXED of $TOTAL listings need processing"
    exit 1
fi