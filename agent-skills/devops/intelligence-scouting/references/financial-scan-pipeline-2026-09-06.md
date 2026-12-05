# Intelligence Scouting — Financial Scan Pipeline (2026-09-06)

## Working Example: SBOS Unified Financial Report

This is a **proven, live instance** of the Intelligence Scouting 4-layer architecture:

```
┌──────────────────────────────────────┐
│  Python Scrapers (cron, 0 1 * * *)   │  ← sb_financial_market_markers.py (multi-source, dedup, polite delays)
│  sb_strategy_registry.py             │  ← seeds strategy configs
│  sb_trade_logger.py                  │  ← logs trades (currently empty)
├──────────────────────────────────────┤
│  PostgreSQL Tables                   │  ← market_markers, strategy_registry, trade_log, backtest_runs,
│                                       │     money_flow, market_intel_signals, market_intelligence
├──────────────────────────────────────┤
│  Hermes Cron (24/7)                  │  ← sb_unified_financial_report.py orchestrates + KB push
├──────────────────────────────────────┤
│  Knowledge Bridge + here-now         │  ← KB to brian/meghan + markdown report to here-now/financial/
└──────────────────────────────────────┘
```

## Table Schemas (Verified)

```sql
-- market_markers: 3341 rows total (verified Sep 6 21:32 UTC), 39 in last 1h ingestion cycle
CREATE TABLE public.market_markers (
    id bigserial PRIMARY KEY,
    marker_date date NOT NULL DEFAULT CURRENT_DATE,
    marker_time time without time zone NOT NULL DEFAULT now(),
    symbol text NOT NULL,
    timeframe text NOT NULL DEFAULT '1d',
    marker_type text NOT NULL CHECK (marker_type IN ('price','volume','onchain','derivatives','sentiment','macro','technical')),
    marker_name text NOT NULL,
    value numeric(30,8) NOT NULL,
    value_text text,
    unit text,
    direction text CHECK (direction IN ('bullish','bearish','neutral','unknown')),
    strength text CHECK (strength IN ('weak','moderate','strong','extreme')),
    source text NOT NULL DEFAULT 'coingecko',
    context jsonb DEFAULT '{}',
    expires_at timestamptz,
    created_at timestamptz NOT NULL DEFAULT now()
);

-- strategy_registry: 3 strategies, all 'testing'
CREATE TABLE public.strategy_registry (
    id bigserial PRIMARY KEY,
    name text NOT NULL UNIQUE,
    category text NOT NULL CHECK (category IN ('crypto','forex','options','equities','multi')),
    description text,
    entry_rules jsonb NOT NULL DEFAULT '{}',
    exit_rules jsonb NOT NULL DEFAULT '{}',
    risk_rules jsonb NOT NULL DEFAULT '{}',
    target_monthly_return numeric(5,2),
    max_drawdown_pct numeric(5,2),
    confidence text DEFAULT 'medium',
    status text NOT NULL DEFAULT 'testing' CHECK (status IN ('testing','live','archived')),
    tags text[] DEFAULT '{}',
    created_at timestamptz NOT NULL DEFAULT NOW(),
    updated_at timestamptz NOT NULL DEFAULT NOW()
);

-- trade_log: 0 rows (EMPTY)
CREATE TABLE public.trade_log (
    -- columns per sb_trade_logger.py
);

-- money_flow: 0 rows since Sep 1 (EMPTY - REVENUE ENGINE GAP)
CREATE TABLE public.money_flow (
    id serial PRIMARY KEY,
    transaction_type text NOT NULL CHECK (transaction_type IN ('income','expense','profit','adjustment')),
    category text NOT NULL CHECK (category IN (...50+ categories...)),
    amount numeric(10,2) NOT NULL,
    description text,
    build_id integer REFERENCES build_systems(id),
    monthly_plan_id integer REFERENCES monthly_plans(id),
    date date NOT NULL DEFAULT CURRENT_DATE,
    created_at timestamp without time zone DEFAULT now(),
    owning_agent text,
    stream_tier text CHECK (stream_tier IN ('primary','secondary','support','pre-revenue')),
    system text,
    stream_group text
);
```

## Key Findings

### What Works
- **Market marker ingestion**: 39 markers per run from 2 sources (CoinGecko: 38 markers across 4 data types — price, 24h_change, 7d_change, market_cap — × 8 coins; alternative.me: 1 Fear&Greed sentiment). Run composition: 24 price + 4 macro + 10 technical (dominance) + 1 sentiment = 39. Note: `ingest_global()` writes BOTH `marker_type='macro'` (4 rows) AND `marker_type='technical'` (10 dominance rows), but the script prints them as a single "Global/macro/dominance markers: 14" line — don't trust the label alone, verify by marker_type.
- **Strategy registry**: 3 crypto strategies seeded (btc_4h_ma_cross 10%, eth_side_momentum 12%, altair_pick_5pct 15%)
- **Unified report generation**: Runs all sub-scripts, builds markdown, pushes KB to `brian` + `meghan-alpha`
- **KB push**: Uses `ecosystem_central.public.knowledge_bridge` (source_agent/target_agent/message/urgency)

### What's Broken (Revenue Engine Gap)
| Component | Status | Blockers |
|-----------|--------|----------|
| `money_flow` | Empty (0 rows) | No automated revenue entry from Oliabo/GotBackup/affiliate/hardware |
| `trade_log` | Empty (0 rows) | No trades executed, no broker integration |
| `backtest_runs` | Empty (0 rows) | Strategies seeded but never backtested |
| `market_intel_signals` | Empty (0 rows) | No signal generation from markers |
| Daily brief | Stale (last Sep 4) | sbos_daily_markets_ai_brief.py not running |

### Infrastructure Blockers
- **DeepSeek**: NEGATIVE balance (−$0.35 Sep 4 22:40 UTC) — hard stop for ALL DeepSeek-funded enrichment
- **Vera Enricher**: DOWN (inactive per Lyra cycles 214-217)
- **MSV Backlog**: 1.23M lookup + 529K enrich pending
- **KB Schema Confusion**: Three `knowledge_bridge` tables with incompatible schemas (see below)

## Three `knowledge_bridge` Tables — Architecture Note

| Table | Database.Schema | Columns | Purpose |
|-------|-----------------|---------|---------|
| `knowledge_bridge` | `altair.public` | `id, target, source, message, created_at, resolved_at, resolved_by` | Revenue scan agent-to-agent bus |
| `knowledge_bridge` | `ecosystem_central.altair` | `id, sender, target, subject, body, urgency, created_at, read_at` | Meghan/CEO strategic bridge |
| `knowledge_bridge` | `ecosystem_central.public` | `id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by` | Unified report + general agent-to-agent |

**Critical**: These are THREE DIFFERENT TABLES with INCOMPATIBLE SCHEMAS. The unified report uses `ecosystem_central.public.knowledge_bridge`. The revenue scan uses `altair.public.knowledge_bridge`. The Meghan bridge is `ecosystem_central.altair.knowledge_bridge`.

## Pattern Compliance Check

| Architecture Layer | Compliant? | Notes |
|-------------------|------------|-------|
| Python scraper (cron, --no-agent) | ✅ | sb_financial_market_markers.py runs standalone |
| PostgreSQL tables | ✅ | All tables exist with proper indexes |
| Hermes cron (24/7) | ✅ | sb_unified_financial_report.py runs daily 0 1 * * * |
| Knowledge Bridge | ⚠️ | Works but wrong table for revenue scan (uses public.knowledge_bridge instead of altair.public.knowledge_bridge) |
| people_unified sync | ❌ | Not implemented for financial data |
| HEARTBEAT.md queries | ❌ | Not created for this pipeline |

## Next Steps to Harden

1. **Wire revenue entry** → `money_flow` from Oliabo, GotBackup, affiliate, hardware flips
2. **Deploy backtests** → Run vectorized backtests on strategy_registry, populate backtest_runs
3. **Generate signals** → `market_intel_signals` from marker anomalies (dominance shifts, volume spikes)
4. **Fix KB target** → Revenue scan should use `altair.public.knowledge_bridge` (source/target/message)
5. **Add HEARTBEAT.md** → SQL queries for new markers, strategy status, trade PnL, money_flow entries
6. **Regenerate daily brief** → Fix sbos_daily_markets_ai_brief.py cron

## Ingestion Analysis — Sep 6, 21:32 UTC Cycle

### Script verification
- `sb_financial_market_markers.py` output matched DB exactly: 39 markers inserted via `ON CONFLICT DO NOTHING` (dedup safe).
- Sources in last ingestion: CoinGecko (38 rows) + alternative.me (1 row).
- No errors logged. Ingestion took ~2.5s (16:32:45.52 → 16:32:47.97 UTC).

### Marker type breakdown (DB-verified)
| marker_type | Count in cycle | What it tracks |
|---|---|---|
| `price` | 24 | 8 coins × {price, change_24h, market_cap} (7d_change is NULL, skipped) |
| `macro` | 4 | global_total_market_cap_usd, global_total_volume_usd, global_market_cap_change_24h_usd, global_volume_change_24h_usd |
| `technical` | 10 | Per-coin market_cap_dominance % (BTC, ETH, USDT, BNB, XRP, USDC, TRX, STET, ZEC, +1) |
| `sentiment` | 1 | Fear & Greed Index (alternative.me) |

### Current market state (from this cycle)
- **Fear & Greed**: 73/100 — Greed (bullish, strong)
- **Global market cap**: $2.704T (bullish marker direction, but 24h change is -2.86% → bearish)
- **24h market cap change**: -2.86% (bearish, strong)
- **24h volume change**: +12.19% (bullish, strong)
- **BTC dominance**: 59.14% (bullish)
- **ETH dominance**: 11.29% (neutral)

### Notable divergence — Bull Battery
Market cap is declining (-2.86%) on surging volume (+12.19%) while Fear & Greed stays at 73 (Greed). This "bull battery" pattern — falling cap on rising liquidity with complacent sentiment — leans toward **distribution risk** (smart money exiting while retail stays greedy). Watch for follow-through: if cap keeps falling with volume, rotate toward cash/stable pairs; if cap recovers, this was a shakeout.

### Timing gap
- Ingestion cron runs at ~21:32 UTC (16:32 CDT).
- `sb_unified_financial_report.py` runs at ~13:53 UTC (08:53 CDT).
- **The daily report always uses the PREVIOUS day's ingestion data** (~7.5h lag). See Pitfalls in SKILL.md.