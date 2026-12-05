---
name: sbos-financial-market-data
description: SBOS crypto market marker ingestion and unified financial reporting pipeline
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Financial Market Data Pipeline

Use when working with SBOS crypto market marker ingestion, unified financial reports, or the market_markers database table. Covers CoinGecko + Alternative.me FNG data collection and daily unified reporting.

## Pipeline Overview

```
sb_financial_market_markers.py → public.market_markers → sb_unified_financial_report.py → here-now/financial/unified-financial-report-YYYY-MM-DD.md
```

### Scripts
- **`/home/successbrian/scripts/financial/sb_financial_market_markers.py`** — Ingests price, global/macro, dominance, and sentiment markers
- **`/home/successbrian/scripts/financial/sb_unified_financial_report.py`** — Builds unified report from markers + daily brief + strategy registry + trade log

### Data Sources
- **CoinGecko API** (`/api/v3/simple/price`, `/api/v3/global`) — prices, market cap, volume, dominance
- **Alternative.me FNG** (`/api/v2/fng`) — Fear & Greed Index

### Symbols tracked
BTC, ETH, ADA, KAS, BNB, SOL, DOGE, LTC

## Target Tables
- `public.market_markers` — stores all markers (marker_date, symbol, timeframe, marker_type, marker_name, value, value_text, unit, direction, strength, source, context, created_at)
- `public.strategy_registry` — trading strategies referenced in reports
- `public.trade_log` — trade performance referenced in reports

## ⚠️ PITFALL: No Unique Constraint on market_markers
The table has **NO unique constraint** on `(marker_date, symbol, marker_type, marker_name)`. Each cron run of `sb_financial_market_markers.py` inserts duplicate rows. The `ON CONFLICT DO NOTHING` is a no-op without a constraint.
- **Impact**: 39 markers per run × N runs = N×39 rows. On 2026-09-16, 4 runs produced 156 rows instead of 39 unique.
- **Fix**: `ALTER TABLE public.market_markers ADD CONSTRAINT uk_marker_digest UNIQUE (marker_date, symbol, marker_type, marker_name);`
- Then run script once to let `ON CONFLICT DO NOTHING` deduplicate future runs.
- **Severity**: Inflates daily counts, wastes storage, makes time-series queries need DISTINCT.

## Report Dependencies
`sb_unified_financial_report.py` runs all 3 scripts internally (markers + strategy registry + trade logger) then builds the report. If called from cron, ensure the caller doesn't also run the marker script separately (double ingestion).

## Verification
Run after any pipeline run to confirm data quality:
```sql
-- Marker count today (expect ~39 per run, more if cron runs multiple times)
SELECT marker_type, COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE GROUP BY marker_type;

-- Check for fresh data (created_at within last hour)
SELECT COUNT(*) FROM public.market_markers WHERE marker_date = CURRENT_DATE AND created_at > NOW() - INTERVAL '1 hour';

-- Verify Fear & Greed and BTC dominance are present
SELECT marker_name, value_text, direction FROM public.market_markers WHERE marker_date = CURRENT_DATE AND marker_name IN ('fear_greed_index', 'market_cap_dominance') ORDER BY created_at DESC LIMIT 10;
```

## Report Output
- Location: `/home/successbrian/here-now/financial/unified-financial-report-YYYY-MM-DD.md`
- Sections: Daily Brief (from `daily-markets-ai-brief-*`), Key Market Markers, Strategy Registry, Trade Performance, Targets
- Also pushed to knowledge_bridge → Brian + Meghan (first 3000 chars)
- **Common issue**: If no daily brief file exists, report falls back to the oldest available (may be days stale). Check `here-now/financial/daily-markets-ai-brief-*.md` freshness.

## Related
- SBOS script runners cron (`/etc/cron.d/sbos-script-runners`) — check if marker scripts are scheduled here
- `daily_gap_analyzer.py` — runs at 01:00 daily, may surface pipeline gaps
- Knowledge bridge messages use urgency 'important' for reports
