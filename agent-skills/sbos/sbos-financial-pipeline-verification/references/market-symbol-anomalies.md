# Market Symbol Anomalies

Tracking symbols found in `public.market_markers` that are not in the expected SYMBOLS list of `sb_financial_market_markers.py`.

## Expected Symbols
BTC, ETH, ADA, KAS, BNB, SOL, DOGE, LTC (plus GLOBAL, MARKET for aggregate markers)

## Known Anomalies

### Sep 19, 2026 — STET, TRX, ZEC, XRP in dominance markers
- **Found**: 4 symbols with `market_cap_dominance` markers in DB but NOT in script SYMBOLS list
- **Values**: STET 0.91%, TRX 1.16%, ZEC 0.88%, XRP 3.14% (all bearish)
- **Script grep**: 0 matches for these symbols in sb_financial_market_markers.py
- **Hypothesis**: Prior script version or manual insert. CoinGecko global endpoint may include extra symbols.
- **Status**: Anomaly logged, not investigated further. Low severity (dominance data from CoinGecko global).
- **Action**: Verify whether CoinGecko global endpoint returns extra symbols; decide whether to add to SYMBOLS list or filter.

### Sep 19, 2026 — FNG reported as 56 but markers show 71 (report staleness)
- **Found**: Unified report for 2026-09-19 shows FNG=56/100 Greed while market_markers table shows 71/100 Greed
- **Root cause**: Report's Daily Brief section sourced from `daily-markets-ai-brief-2026-09-18.md` (Sep 18 14:36 UTC), not fresh brief for Sep 19
- **Impact**: Report sentiment data is 24h+ stale even though markers are current
- **Status**: Bug identified, fix not yet applied to report generation pipeline
- **Action**: Either regenerate daily brief for Sep 19 before building report, or patch report's Key Market Markers section post-generation
- **See also**: `references/freshness-verification-2026-09-19.md`