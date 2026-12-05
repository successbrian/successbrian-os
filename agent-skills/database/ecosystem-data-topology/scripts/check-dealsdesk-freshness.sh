#!/bin/bash
# DealsDesk Freshness Check — run directly to verify data is flowing
# Usage: ./check-dealsdesk-freshness.sh
# Connects to ecosystem_central; checks key tables for recent activity.

DB_ARGS="-h /var/run/postgresql -U successbrian -d ecosystem_central"

echo "=== DealsDesk Outbox (last 24h) ==="
psql $DB_ARGS -t -A -c "SELECT COUNT(*) || ' msgs' FROM public.successbrian_outbox WHERE agent='dealsdesk' AND created_at >= NOW() - INTERVAL '24 hours';"
psql $DB_ARGS -t -A -c "SELECT 'last: ' || MAX(created_at) FROM public.successbrian_outbox WHERE agent='dealsdesk';"

echo ""
echo "=== Listing Freshness ==="
for tbl in "public.marketplace_listings:scraped_at" "public.raw_listings:ingested_at" "public.deal_pipeline:created_at"; do
  TABLE=$(echo $tbl | cut -d: -f1)
  COL=$(echo $tbl | cut -d: -f2)
  MAX_TS=$(psql $DB_ARGS -t -A -c "SELECT MAX($COL) FROM $TABLE;" 2>/dev/null)
  COUNT=$(psql $DB_ARGS -t -A -c "SELECT COUNT(*) FROM $TABLE;" 2>/dev/null)
  echo "$TABLE: $COUNT records, last $COL = $MAX_TS"
done

echo ""
echo "=== Deals Table ==="
psql $DB_ARGS -t -A -c "SELECT 'deals: ' || COUNT(*) || ' records' FROM public.deals;"

echo ""
echo "=== Undelivered Outbox ==="
psql $DB_ARGS -t -A -c "SELECT COUNT(*) || ' undelivered' FROM public.successbrian_outbox WHERE telegram_message_id IS NULL AND created_at >= NOW() - INTERVAL '24 hours';"
