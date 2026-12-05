# Market Marker Duplicate Pollution — Sep 11, 2026

## Symptom
Market marker ingestion script (sb_financial_market_markers.py) reported success — 39 markers ingested (24 price, 14 global/technical, 1 sentiment). But the DB contained 273 rows for the same day instead of the expected 39.

## Root Cause
The `market_markers` table has **no unique constraint on the natural key**. The primary key is a surrogate `id bigint` with auto-increment; the only other index is a non-unique `(symbol, marker_date)`. The ingestion script uses `INSERT ... ON CONFLICT DO NOTHING`, but `ON CONFLICT DO NOTHING` only suppresses conflicts against a **unique or exclusion constraint**. With no unique constraint to violate, every insert succeeds — even for an identical (marker_date, marker_time, marker_type, marker_name, symbol) business row. The script returned no error and reported full insertion, making the failure completely silent.

## Diagnosis
```sql
-- 1. Confirm the table schema has no natural-key constraint
\d public.market_markers
-- Result: only idx_markers_pkey (id) + idx_market_markers_symbol_date (non-unique) + idx_market_markers_type (non-unique)

-- 2. Count distinct vs total for the current date
SELECT
  COUNT(DISTINCT marker_date || '|' || marker_time || '|' || marker_type || '|' || marker_name || '|' || symbol) AS distinct_combos,
  COUNT(*) AS total
FROM public.market_markers
WHERE marker_date = CURRENT_DATE;
-- Result: 273 distinct_combos, 273 total — every row is "unique" by surrogate id

-- 3. Group by the natural key to see duplication per run
SELECT marker_type, marker_time, COUNT(*)
FROM public.market_markers WHERE marker_date = CURRENT_DATE
GROUP BY marker_type, marker_time ORDER BY marker_type, marker_time;
-- Result: 7 distinct marker_time values — script ran 7 times today
```

## Observed Cron Behavior
The script ran at these times today: 01:23, 07:20, 09:26, 16:23, 16:24, 16:42, 17:31.
Three runs occurred within ~20 minutes (16:23 → 16:24 → 16:42), suggesting possible cron overlap / rapid-fire triggers that should be throttled with a lock or debounce.

## Fix
```sql
-- Add unique constraint on the natural key (backfill deduplicates first)
DELETE FROM public.market_markers
WHERE ctid NOT IN (
  SELECT MIN(ctid) FROM public.market_markers
  WHERE marker_date = CURRENT_DATE
  GROUP BY marker_date, marker_time, marker_type, marker_name, symbol
);

ALTER TABLE public.market_markers
ADD CONSTRAINT uq_market_markers_key
UNIQUE (marker_date, marker_time, marker_type, marker_name, symbol);
```

## Impact
The downstream `sb_unified_financial_report.py` queries `market_markers` with `WHERE marker_date = CURRENT_DATE` and aggregates counts/sums. With 7x duplicates, all derived metrics (closed trades, total PNL, win rates, etc.) were inflated.

## General Pattern
Any ingestion script using `ON CONFLICT DO NOTHING` without a verified unique constraint on the natural key is vulnerable to silent duplicate pollution. Always check `pg_constraint` before trusting an upsert.
