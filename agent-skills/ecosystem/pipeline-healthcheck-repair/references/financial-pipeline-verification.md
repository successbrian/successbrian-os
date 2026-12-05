# Financial Pipeline Verification Patterns

## Market Marker Pipeline Check
Run after `sb_financial_market_markers.py` or `sb_unified_financial_report.py`:

```sql
-- Check marker count (expect ~39 per run, 40-60 if cron ran multiple times)
SELECT marker_type, COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE GROUP BY marker_type;

-- Verify no duplicates
SELECT marker_date, marker_type, marker_name, symbol, COUNT(*) as cnt
FROM public.market_markers WHERE marker_date = CURRENT_DATE
GROUP BY marker_date, marker_type, marker_name, symbol HAVING COUNT(*) > 1;

-- Check KB delivery (report may succeed but KB push silently fail)
SELECT COUNT(*) FROM public.knowledge_bridge
WHERE message LIKE '%Unified Financial Report%' AND created_at > NOW() - INTERVAL '1 hour';
```

## Key Gotchas
- **Database**: markers in `ecosystem_central`, not `altair`
- **KB push silent failure**: `sb_unified_financial_report.py` wraps KB inserts in try/except — always verify separately
- **uk_marker_digest**: UNIQUE constraint on `(marker_date, symbol, marker_type, marker_name)` — prevents duplicates from repeated cron runs
- **Marker count discrepancy**: script may report 39 while DB has 40 due to API variability across runs (no duplicates, just one extra coin in market_cap_percentage)
