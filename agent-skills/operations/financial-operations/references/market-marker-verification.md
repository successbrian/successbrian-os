# Market Marker Verification Notes

Session-specific verification pattern from the 2026-09-11 ingestion run.

## What the script output proves

The script's final `Total markers ingested: 39` is a count of attempted marker inserts, not proof that 39 rows were newly persisted. Verify against PostgreSQL using the exact run window:

```sql
SELECT marker_type, COUNT(*) AS rows
FROM public.market_markers
WHERE created_at >= TIMESTAMPTZ '2026-09-11 09:26:00+00'
  AND created_at <  TIMESTAMPTZ '2026-09-11 09:27:00+00'
GROUP BY marker_type
ORDER BY marker_type;
```

For this run, the exact window contained 39 rows: 24 price, 4 macro, 10 technical, and 1 sentiment. A daily count was 117 rows across 9 runs, so a daily count must never be reported as the number of snapshots or as proof of new rows.

## Idempotency check

`INSERT ... ON CONFLICT DO NOTHING` prevents duplicates only when a matching unique or exclusion constraint exists. Before claiming idempotency, inspect constraints:

```sql
SELECT conname, pg_get_constraintdef(oid)
FROM pg_constraint
WHERE conrelid = 'public.market_markers'::regclass
  AND contype IN ('u', 'x');
```

If no suitable unique constraint exists, report duplicate risk and do not call the ingest path idempotent. A safe dedupe plan requires a rollback story and user approval before destructive cleanup.

## CoinGecko dominance normalization

CoinGecko can return IDs outside the script's short symbol table, including `steth` and `figr_heloc`. The fallback `coin.upper()[:4]` produces `STET` and `FIGR`, which may not be canonical tickers. Add explicit ID-to-symbol mappings or preserve the CoinGecko coin ID in context instead of deriving tickers by truncation.

## Reporting rule

Report the exact run-window verification, latest key snapshot, and any data-quality caveat. Do not infer the number of runs from a daily row count, and do not claim `39 new rows` unless the run-window query and conflict behavior support it.
