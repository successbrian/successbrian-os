# Freshness Verification — Sep 19, 2026

## Marker Ingestion Result
- **Total markers**: 39 (24 price, 4 macro, 10 technical, 1 sentiment)
- **Unique**: 39/39 (0 duplicates, uk_marker_digest confirmed active)
- **Created at**: 2026-09-18 20:28 UTC (01:28 UTC Sep 19)
- **Freshness at verification**: 0 markers in last 1 hour (~8h old at time of check)

## Key Values
- **BTC price**: $81,244 (marker), $80,633 (report) — discrepancy due to stale brief
- **BTC 24h change**: +6.17% (marker), +5.03% (brief) — brief is from prior day
- **Fear & Greed**: 71/100 Greed (marker), 56/100 Greed (report) — FNG STALENESS CONFIRMED
- **All 8 symbols**: Positive 24h change (all bullish)

## Report Issue
Unified report uses daily brief from Sep 18 14:36 UTC. FNG and prices in report reflect brief date, not report generation date.

## Verification Script Result
1. ✅ Marker counts correct (39 total, 4 types)
2. ⚠️ Freshness: 0 (expected for morning cron runs)
3. ✅ Key markers present (FNG, dominance)
4. ✅ Report exists (66 lines, contains FNG + Strategy Registry)
5. ✅ 0 duplicates (constraint working)