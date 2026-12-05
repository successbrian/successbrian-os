#!/usr/bin/env bash
# verify_backfill_manual.sh — Manual verification when bundled scripts are absent.
# Usage: bash scripts/verify_backfill_manual.sh [DB_HOST] [DB_USER] [DB_NAME]
# Defaults: localhost / successbrian / ecosystem_central
# Works in one-shot cron mode (no heredocs, no execute_code, no Python heredocs).
#
# Bundles: table existence check, unindexed count (all-listing coverage),
# and recent parsed_at activity into a single pass.
# Exit 0 = caught up (0 unindexed). Exit 1 = unindexed listings remain.

DB_HOST="${1:-localhost}"
DB_USER="${2:-successbrian}"
DB_NAME="${3:-ecosystem_central}"
PSQL="psql -h $DB_HOST -U $DB_USER -d $DB_NAME -Atc"

echo "=== Verify 1: Table existence ==="
for t in marketplace_listings listing_hash_index products builds build_components; do
  r=$($PSQL "SELECT COUNT(*) FROM pg_tables WHERE schemaname='public' AND tablename='$t';")
  if [ "$r" = "1" ]; then
    echo "OK: $t exists"
  else
    echo "MISSING: $t"
    exit 1
  fi
done

echo ""
echo "=== Verify 2: Unindexed count (all-listing coverage) ==="
UNINDEXED=$($PSQL "SELECT COUNT(*) FROM marketplace_listings ml LEFT JOIN listing_hash_index lhi ON ml.id = lhi.listing_id WHERE lhi.listing_id IS NULL;")
echo "Unindexed (all listings, incl NULL title): $UNINDEXED"

echo ""
echo "=== Verify 3: Recent parsed_at activity (5 min window) ==="
RECENT=$($PSQL "SELECT COUNT(*) FROM listing_hash_index WHERE parsed_at >= now() - interval '5 minutes';")
MAX_PA=$($PSQL "SELECT COALESCE(MAX(parsed_at)::text, 'NULL') FROM listing_hash_index WHERE parsed_at >= now() - interval '5 minutes';")
echo "Recent rows: $RECENT, Max parsed_at: $MAX_PA"

echo ""
echo "=== Verdict ==="
if [ "$UNINDEXED" = "0" ]; then
  echo "Caught up: 0 unindexed of all listings."
  exit 0
else
  echo "UNINDEXED REMAIN: $UNINDEXED listings need processing."
  exit 1
fi
