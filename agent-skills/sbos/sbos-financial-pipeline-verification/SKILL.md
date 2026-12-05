---
name: sbos-financial-pipeline-verification
description: Verify SBOS market marker data quality and report accuracy
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Financial Pipeline Verification

Use when verifying crypto market marker ingestion quality, detecting data anomalies in `public.market_markers`, or validating unified financial reports. Complements `sbos-financial-market-data` (ingestion) with quality assurance checks.

## Scope

- Verify marker counts, uniqueness, and freshness
- Detect unknown symbols or data anomalies in `public.market_markers`
- Validate unified report accuracy and daily brief freshness
- Confirm DB routing (markers in `ecosystem_central`, not `altair`)

## Pipeline Verification Queries

```sql
-- Marker count today by type (expect ~39 per run: 24 price + 14 macro/technical + 1 sentiment)
SELECT marker_type, COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE GROUP BY marker_type ORDER BY marker_type;

-- Check for duplicates (total should equal unique)
SELECT COUNT(*) as total, COUNT(DISTINCT (marker_date, symbol, marker_type, marker_name)) as unique_rows FROM public.market_markers WHERE marker_date = CURRENT_DATE;

-- Freshness check
SELECT COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE AND created_at > NOW() - INTERVAL '2 hours';

-- Unknown symbols (expected: BTC, ETH, ADA, KAS, BNB, SOL, DOGE, LTC, GLOBAL, MARKET only)
SELECT DISTINCT symbol FROM public.market_markers WHERE marker_date = CURRENT_DATE AND symbol NOT IN ('BTC','ETH','ADA','KAS','BNB','SOL','DOGE','LTC','GLOBAL','MARKET');
```

## Data Quality Checks

### Unknown Symbols
If symbols appear in markers that aren't in the SYMBOLS list of `sb_financial_market_markers.py` (expected: BTC, ETH, ADA, KAS, BNB, SOL, DOGE, LTC, plus GLOBAL and MARKET for aggregate markers), flag as anomaly. Likely from prior script version or manual insert. Track at `references/market-symbol-anomalies.md`.

**Known anomaly (Sep 19)**: STET, TRX, ZEC, XRP appear in `market_cap_dominance` rows but are NOT in the script's SYMBOLS list. 4 of 10 dominance markers are from unrecognized symbols.

### Daily Brief Freshness
The unified report falls back to the oldest available daily brief if `daily-markets-ai-brief-YYYY-MM-DD.md` doesn't exist for the current date. Before running `sb_unified_financial_report.py`, check brief freshness:
```bash
ls -t /home/successbrian/here-now/financial/daily-markets-ai-brief-*.md | head -1
```
If latest brief is >24h old, note staleness in the report.

### Report Verification
After generating a report, confirm:
- Prices in report match current `market_markers` values (not stale brief values)
- Strategy registry entries match `public.strategy_registry` in `ecosystem_central`
- Trade performance reflects actual trade_log state (0 trades = strategies in testing)
- **Fear & Greed matches**: Cross-check FNG in report against `market_markers` table — the report may use a stale value from the daily brief markdown. If FNG in report differs from markers table, the brief is the source of the lag, not the markers.

### ⚠️ Pitfall: FNG Staleness in Unified Reports
`sb_unified_financial_report.py` sources the Daily Brief section from `daily-markets-ai-brief-YYYY-MM-DD.md` markdown, NOT live from `market_markers`. The Fear & Greed Index in the report can be hours or days stale even when marker data is fresh.
- **Impact**: Report shows FNG=56 while markers table shows 71 (Sep 19, 2026 incident).
- **Detection**: `SELECT marker_name, value_text FROM public.market_markers WHERE marker_date = CURRENT_DATE AND marker_name = 'fear_greed_index';` then compare to report text.
- **Fix**: Regenerate the daily brief first, or patch the Key Market Markers section of the existing report with current FNG from markers table.
- **Severity**: Medium — misleading sentiment data in otherwise accurate report.

### ⚠️ Pitfall: Freshness Window Ambiguity
The verify script (`verify-financial-pipeline.sh`) uses `INTERVAL '1 hour'` for freshness. This skill uses `INTERVAL '2 hours'`. For cron-runs at ~01:00 UTC, both windows will typically return 0 fresh markers (data collected ~8h ago by morning). Use `INTERVAL '24 hours'` to confirm markers exist for today, then check `marker_time` for recency within the day.

## DB Routing
- **Market markers**: `ecosystem_central` (`DB_DSN = postgresql://successbrian@localhost:5432/ecosystem_central`)
- **Second brain**: `altair` database
- **Knowledge bridge**: `altair` database
- Do NOT mix table queries across DBs without switching connection

## Report Generation
```bash
python3 /home/successbrian/scripts/financial/sb_unified_financial_report.py
```
Runs markers + strategy registry + trade logger internally. Safe to run standalone — no double-ingestion risk outside cron.

## Related
- `sbos-financial-market-data` — ingestion pipeline (note: markers DB is ecosystem_central, not altair)
- `postgres-database-verification` — general PG schema verification
- `references/market-symbol-anomalies.md` — tracking reference for unknown symbols and FNG staleness
- `references/freshness-verification-2026-09-19.md` — Sep 19 marker verification evidence and report bug details