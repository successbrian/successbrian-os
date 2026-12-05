#!/usr/bin/env bash
# verify_backfill_cron.sh — Cron-safe one-command verification for DealsDesk canonical hash backfill
# Use this when scripts/verify_backfill.sh is unavailable at the runtime path.
# Works in one-shot cron mode (no heredocs, no execute_code).
# Exits 0 = caught up, exits 1 = unindexed listings remain or error.
# Usage: bash scripts/verify_backfill_cron.sh

set -euo pipefail

DB_HOST="localhost"
DB_USER="successbrian"
DB_NAME="ecosystem_central"
COLLAB="/home/successbrian/collab/dealsdesk-canonical-hash"

echo "=== DealsDesk Canonical Hash Backfill Verification (cron-safe) ==="
echo "DB: $DB_HOST/$DB_NAME as $DB_USER"
echo ""

# 1. Verify all five tables exist
echo "[1/5] Checking required tables exist..."
TABLES=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -c "SELECT string_agg(tablename, ', ') FROM pg_tables WHERE schemaname='public' AND tablename IN ('marketplace_listings','listing_hash_index','products','builds','build_components') ORDER BY tablename;")
MISSING=""
for t in marketplace_listings listing_hash_index products builds build_components; do
  if [[ "$TABLES" != *"$t"* ]]; then MISSING="$MISSING $t"; fi
done
if [[ -n "$MISSING" ]]; then
  echo "  FAIL: Missing tables:$MISSING"
  exit 1
fi
echo "  OK: All 5 tables present"

# 2. Count unindexed and total
echo "[2/5] Counting listings..."
UNINDEXED=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -c "SELECT COUNT(*) FROM marketplace_listings ml LEFT JOIN listing_hash_index lhi ON ml.id = lhi.listing_id WHERE lhi.listing_id IS NULL AND ml.title IS NOT NULL;" | xargs)
TOTAL=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -c "SELECT COUNT(*) FROM marketplace_listings;" | xargs)
echo "  Unindexed: $UNINDEXED / Total: $TOTAL"

# 3. Recent parsed_at activity
echo "[3/5] Checking recent parsed_at activity..."
RECENT=$(psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" -t -c "SELECT COUNT(*), COALESCE(MAX(parsed_at)::text, 'NULL') FROM listing_hash_index WHERE parsed_at >= now() - interval '5 minutes';" | xargs)
echo "  Recent: $RECENT"

# 4. Check backfill.py exists
echo "[4/5] Checking backfill.py..."
if [[ ! -f "$COLLAB/backfill.py" ]]; then
  echo "  FAIL: backfill.py not found at $COLLAB/backfill.py"
  exit 1
fi
echo "  OK"

# 5. Verdict
echo "[5/5] Final verdict..."
if [[ "$UNINDEXED" -eq 0 ]]; then
  echo "  CAUGHT UP — All $TOTAL listings indexed"
  exit 0
else
  echo "  UNINDEXED REMAIN — $UNINDEXED of $TOTAL listings need processing"
  exit 1
fi