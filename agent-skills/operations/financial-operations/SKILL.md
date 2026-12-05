---
name: financial-operations
description: Financial intel, strategies, backtests, trade logs, reports.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Financial Operations

## Purpose
Operate the SBOS financial system: daily market intelligence, marker ingestion, strategy/backtest/trade lifecycle, unified reporting, and AnythingLLM Financial workspace maintenance. This is the single source of truth for trading-related artifacts and content planning.

## Triggers
- "daily markets brief" / "financial brief" / "markets+AI brief"
- "market markers" / "price markers" / "macro markers" / "dominance markers" / "Fear & Greed"
- "strategy registry" / "backtest" / "trade log" / "trade performance"
- "unified financial report"
- "Financial workspace" / "AnythingLLM financial"
- "financial content planning" / "trading content angles"
- Portfolio evaluator / allocation drift / 10% monthly target / 15% stretch
- "sports betting" / "find sharp bettors" / "scout bettors" — redirect to scout/network-map, not automation
- "where is money moving" / "macro flow" / "cross-asset regime" — the unified report + correlation layer is the answer

## Architecture

### Data Flow
```
CoinGecko/Reddit/feeds
    ↓
sb_financial_market_markers.py   → public.market_markers (4x/day)
    ↓
sbos_daily_markets_ai_brief.py   → here-now/daily-markets-ai-brief-YYYY-MM-DD.md
    ↓
sb_unified_financial_report.py   → here-now/financial/unified-financial-report-YYYY-MM-DD.md
    ↓
knowledge_bridge / A2A broadcast
    ↓
AnythingLLM Financial workspace (when worker healthy)
```

### Tables
- `public.market_markers` — price, volume, macro, sentiment, technical, onchain, derivatives markers
- `public.market_intelligence` — brief-derived intel
- `public.strategy_registry` — strategy definitions with entry/exit/risk rules
- `public.backtest_runs` — backtest results with Sharpe, win rate, profit factor, monthly returns
- `public.trade_log` — open/closed trades with direction, entry/exit, PnL, thesis, invalidation, confidence
- `public.portfolio_holdings` / `public.portfolio_allocations` — paper allocation tracking
- `public.knowledge_bridge` — brief delivery to Brian/Meghan

### Marker Ingestion Rules
- **Dominance source:** use CoinGecko `/global` `market_cap_percentage` dict; it returns clean coin -> pct mappings (btc, eth, sol, bnb, xrp, etc.). Store each coin as `marker_name='market_cap_dominance'` with `symbol` set to the coin ticker.
- **Global totals source:** use CoinGecko `/global` `total_market_cap.usd`, `total_volume.usd`, `market_cap_change_percentage_24h_usd`, `volume_change_percentage_24h_usd`. Extract USD scalars explicitly.
- **Do NOT iterate** `total_market_cap` or `total_volume` as full dicts — they are keyed by currency code and produce junk rows like AED/ARS/VEf if stored blindly.
- **Sentiment:** Fear & Greed from `https://api.alternative.me/fng/?limit=1&format=json` — store as `marker_name='fear_greed_index'` with `symbol='MARKET'`, value 0-100, classification text in `value_text`.
- **Direction heuristics:**
  - Fear & Greed: >=60 bullish, <=40 bearish, else neutral. Strength: >=80 or <=20 = extreme; >=70 or <=30 = strong; else moderate.
  - Dominance: >50% bullish, <10% bearish, else neutral.
  - Changes (24h, 7d, global market cap change): positive bullish, negative bearish, zero neutral.
- **Idempotency:** `insert_marker()` uses `INSERT ... ON CONFLICT DO NOTHING`. A unique constraint on `(marker_date, marker_time, symbol, marker_type, marker_name)` prevents duplicate dominance/sentiment rows on repeated cron runs. If a backfill creates historical duplicates, dedupe with: `DELETE FROM public.market_markers WHERE id NOT IN (SELECT MIN(id) FROM public.market_markers GROUP BY marker_date, marker_time, symbol, marker_type, marker_name);`
- **Unit rule:** dominance/sentiment/change markers are stored in `value` as a float (e.g. 59.07 for 59.07%) with the unit string ('%' or 'index') in `unit`. The display string in `value_text` is for humans; downstream math should use `value`.

### Scripts
- `scripts/financial/sb_financial_market_markers.py` — marker ingestion from CoinGecko + alternative.me
- `scripts/financial/sb_strategy_registry.py` — strategy seeding + listing
- `scripts/financial/sb_trade_logger.py` — open/close trades + performance snapshot
- `scripts/financial/sb_unified_financial_report.py` — combines brief + markers + strategies + trades
- `scripts/financial/create_tasks.py` — creates tasks, projects, and goals from active goals to keep pipeline full
- `scripts/sbos_daily_markets_ai_brief.py` — daily brief generator
- `scripts/sbos_portfolio_evaluator.py` — $100 paper allocation seeding

### Cron Schedule
- 08:00 CDT — SBOS Daily Markets+AI Brief
- 08:30 CDT — SBOS Portfolio Evaluator
- 08:45 CDT — SBOS Unified Financial Report
- Every 4h — SBOS Financial Market Markers
- Every 6h — SBOS Financial Task Creation (create_tasks.py)

### AnythingLLM Workspace
- **Name:** Financial
- **Slug:** financial
- **Local archive:** `/home/successbrian/here-now/financial/`
- **Mirror:** daily briefs mirrored from `here-now/` into `here-now/financial/`
- **Fallback:** if document processing API is offline, use local folder as source of truth
- **Dual use:** content planning for blogs/social + trading strategy decisions — both must be covered in the prompt and KNOWLEDGE-PACK.md

## Lessons Learned
- **CoinGecko `/global` schema:** `total_market_cap` and `total_volume` are currency-keyed dicts, not USD scalars. Use `market_cap_percentage` for dominance; extract USD totals explicitly instead of iterating currency rows.
- **Unified report curation:** show a concise `Key Market Markers` section (Fear & Greed, top dominance, key prices, top macro) rather than dumping all marker rows. Brian prefers filtered + grouped over raw dumps.
- **Workspace purpose:** Financial workspace is for content planning AND trading strategy — prompt and KNOWLEDGE-PACK.md must cover both.
- **Idempotent inserts:** the marker ingest path uses `ON CONFLICT DO NOTHING` so cron can re-run without duplicating. If you change the schema or backfill, dedupe with the MIN(id) GROUP BY query before re-running.
- **Verification pattern:** run the script, then query DB counts for expected marker types, then inspect unified report content. The reusable script is `scripts/verify_financial_pipeline.py` — keep it updated as the pipeline grows.
- **Task creation cycle:** The `create_tasks.py` script keeps the project pipeline full by converting active goals into projects and tasks. Verify by checking for new tasks/projects/goals in the last hour and ensuring system_operations_log entries are created (if logging is functioning).
- **User preference on hype verticals:** for verticals like sports betting, the user prefers the **scout/network-map** play (find winners, capture as people, map their network) over the **automation/execution** play (build a betting system). Sports betting's ROI is low, books limit winners, and the data layer is adversarial. Same scout pattern as oliabo-lead, health-scout, crypto-scout — feed people_unified with `sports_betting_sharp`, `sports_betting_influencer`, `sports_betting_affiliate` tags and map follower/partner networks. See `references/sports-betting-scout-context.md`.
- **Free data source reality (as of 2026-09-02):** See `references/free-data-source-probe.md` for concrete probe results. Summary: crypto + Fear & Greed + ECB forex are reliably free; US indices, VIX, gold, silver, oil need at minimum Twelve Data paid (~$5-10/month). Don't waste hours trying to get free sources for indices/commodities — pivot to FX+crypto regime layer first, then add paid source for full macro.
- **Income realism:** 10-15%/month is ambitious and rare. Most quant funds target 5-10%. Consistent 15% is exceptional. The system won't make money in 30 days; the real value is the flywheel — data → insight → content → audience → leads → revenue. Trading PnL is a byproduct. Don't over-promise on direct trading PnL; emphasize the content/audience lead-gen angle.

## References
- `references/coingecko-ingestion-notes.md` — CoinGecko `/global` field shapes and rate-limit behavior
- `references/free-data-source-probe.md` — concrete probe results for free market data sources as of 2026-09-02
- `references/sports-betting-scout-context.md` — Brian's direction for sports betting: scout/network-map, not automation
- `scripts/verify_financial_pipeline.py` — repeatable verification script for marker ingestion + unified report + cron registration

## Allocation Mandate (Brian, Sep 2)
- **Capital:** $100 live trading across forex/crypto/options/stocks
- **Allocation:**
  - 50% BTC — long-term store
  - 25% ETH-side — ETH/SOL/KAS/ADA bucket
  - 10% KAS — asymmetric alt
  - 10% ADA — stable alt base
  - 5% Altair choice — dynamic, thesis-driven
- **ETH/BTC watch level:** break below 0.028 = structural shift
- **Texit Coin:** merge-mined with DOGE/LTC; tracked separately

## Targets
- Base monthly return: 10%
- Stretch monthly return: 15%
- Risk per trade: ≤2% of account
- Target R:R ≥ 2:1

## Content Planning Templates
- **Comparison post:** X vs Y for specific use case
- **Explainers:** Why [asset] moved today (cite brief + markers)
- **Thread hooks:** 3 things the market is telling us about [theme]
- **Portfolio transparency:** "$100 crypto allocation and why"
- **Cross-asset explainers:** "Why crypto dumped today" — DXY + NASDAQ + Fear & Greed context
- **Flow analysis:** "Where is the smart money moving this week" — dominance + ETF flows + funding rates

## Rules
- Never claim a price/metric without citing the brief file and date
- If data is older than 24h, mark stale and recommend refresh
- Trading recommendations must include: direction, size rationale, invalidation condition, confidence
- Content ideas must include: headline, angle, target audience, CTA
- For sports betting and similar hype verticals: scout, don't automate. Capture winners + their networks as people_unified leads, not as betting automation.
