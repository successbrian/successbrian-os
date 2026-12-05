# Financial System Architecture
Established Jul 23, 2026 — Altair per Brian

## Overview
Research engine at /home/financial_system/ that runs every 30 minutes. Researches financial strategies, accumulates knowledge in brain.json, and flags strategies ready to build.

## Directory Structure
/home/financial_system/
  agents/core_engine.py        — Main 30-min research & learning loop
  agents/financial-system.service — Systemd service file
  agents/start.sh              — Launcher
  knowledge/brain.json          — Accumulated knowledge, strategies, lessons
  strategies/                   — Proposals
  logs/                         — cycle_log.txt, cycle_state.json

## Brian's Preferences (Seeded)
- Cross-exchange crypto arbitrage
- Funding rate arbitrage (perpetual futures) — highest priority, most consistent
- Triangular arbitrage
- Multi-asset allocation (crypto, forex, stocks, commodities)
- AI-driven capital allocation using Qwen 2.5 7B
- Profit-sharing with friends (80/20 split via trade-only API keys)
- Real estate tax liens (IA, FL, TX, AZ)
- PC flipping with AI markup
- AI consulting coaching program
- Vibe-coded SaaS
- Treasury management — trading system is the LIQUIDITY LAYER for all revenue streams
- One Trade / Arbcore — confirmed Ponzi, collapsed April 2026

## Tables (successbrian_os schema)
market_data — raw price feeds (asset_class, symbol, price, volume, bid, ask, source)
signals — trading signals from analysis agents (strategy_name, direction, confidence)
orders — paper and live orders (side, qty, price, status)

## MVP Trade (per Gemini Round 11)
One exchange (Coinbase Advanced), one pair (BTC/USD or ETH/USD), one strategy (RSI mean-reversion on 1h chart, buy below 30, sell at +1.5%, stop at -1.0%). Micro allocation $50-$100.
