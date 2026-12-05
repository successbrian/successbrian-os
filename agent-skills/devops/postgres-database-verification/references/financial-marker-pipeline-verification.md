# Financial Marker Pipeline — Verification Reference

Verified 2026-09-16. Covers `sb_financial_market_markers.py` and `sb_unified_financial_report.py` in `ecosystem_central`.

## Database Location

Market markers, strategy_registry, and trade_log live in **`ecosystem_central`**, NOT `altair`.

```bash
# CORRECT — always use -d ecosystem_central
psql -h /var/run/postgresql -p 5432 -U successbrian -d ecosystem_central -c "SELECT ..."

# WRONG — will fail with "relation does not exist"
psql -h /var/run/postgresql -p 5432 -U successbrian -d altair -c "SELECT ..."
```

## marker_date Timezone

`sb_financial_market_markers.py` records `marker_date` as `datetime.now(timezone.utc).date()` (UTC date). PostgreSQL server TZ is `America/Chicago`.

- Run at 01:16 UTC Sep 17 → stores `marker_date = 2026-09-17` (UTC date)
- `CURRENT_DATE` in psql = CDT date = `2026-09-16` → WON'T match Sep 17 markers
- **Always offset** when querying: `WHERE marker_date = CURRENT_DATE + INTERVAL '5 hours'::date`

## Verification Queries

```sql
-- Marker count (UTC-adjusted date)
SELECT marker_type, COUNT(*) FROM public.market_markers
WHERE marker_date = CURRENT_DATE + INTERVAL '5 hours'::date
GROUP BY marker_type ORDER BY marker_type;

-- Check for duplicates (should be 0 — uk_marker_digest is active)
SELECT marker_date, symbol, marker_type, marker_name, COUNT(*)
FROM public.market_markers
WHERE marker_date = CURRENT_DATE + INTERVAL '5 hours'::date
GROUP BY marker_date, symbol, marker_type, marker_name
HAVING COUNT(*) > 1;

-- Fear & Greed + BTC dominance
SELECT marker_name, value_text, direction FROM public.market_markers
WHERE marker_date = CURRENT_DATE + INTERVAL '5 hours'::date
AND marker_name IN ('fear_greed_index', 'market_cap_dominance')
ORDER BY created_at DESC LIMIT 10;

-- Confirm unique constraint exists
SELECT conname FROM pg_constraint
WHERE conrelid = 'public.market_markers'::regclass AND contype = 'u';
```

## Pipeline Architecture

Two decoupled stages:
1. `sb_financial_market_markers.py` — ingests markers (39 typical: 24 price, 4 macro, 10 dominance, 1 sentiment)
2. `sb_unified_financial_report.py` — builds report (MUST be run separately; NOT triggered by #1)

If cron runs #1 alone, markers will be fresh but the unified report will be stale (8+ hours). Fix: chain scripts in cron or call both explicitly.

## Table Details

| Table | DB | Rows (typical/day) | Key constraint |
|-------|-----|--------------------|-----------------|
| `public.market_markers` | ecosystem_central | 39-40 | uk_marker_digest (unique) |
| `public.strategy_registry` | ecosystem_central | varies | — |
| `public.trade_log` | ecosystem_central | 0 currently | — |
