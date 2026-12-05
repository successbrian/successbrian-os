# Show HN Expanded Search Terms for Forex Prospecting — Sep 3, 2026

## Effective Search Terms Beyond Generic "forex" and "trading"

When GitHub monthly windows are exhausted, these Show HN search terms consistently yielded forex/trading-relevant GitHub repos:

### Consistently Effective Terms
- `Show HN: metatrader` → MT4/MT5 automation, EA development, bridge tools
- `Show HN: forex bot` → Automated trading bots (cautiously filter for forex vs crypto)
- `Show HN: quantitative` → Quant finance, statistical trading strategies
- `Show HN: algo trading` → Algorithmic trading systems, backtesting frameworks
- `Show HN: forex trader` → Trading journals, analysis tools, execution harnesses
- `Show HN: backtest` → Backtesting platforms, strategy evaluation tools
- `Show HN: trading strategy` → Specific trading systems, signal generators

### Less Consistent but Occasionally Useful
- `Show HN: trading` → Requires filtering (many non-finance trading topics)
- `Show HN: scalping` → Often non-forex (ticket scalping, retail, etc.)
- `Show HN: expert advisor` → Frequently non-MT4/MT5 contexts
- `Show HN: currency` → Often pure currency libraries, not trading applications

## Workflow Confirmation
All repos found via these terms successfully processed using the standard forex-scout GitHub workflow:
1. `git clone --filter=blob:none --no-checkout <repo-url>`
2. `git log --all --format='%an|%ae' --no-merges` for full history email extraction
3. Description pre-filter via `is_forex_repo()` (keep/reject regex)
4. Name inference from git author name → email local-part
5. Junk/burner email filtering
6. Standard DB insertion pattern

## Session Results (Sep 3, 2026)
Processed 15+ Show HN-sourced GitHub repos using above terms, yielding 11 new high-quality forex/trading prospects:
- Ribhararnus Pracutian (Metatrader EA developer)
- Dale Roberts (Quantitative finance)
- Mutaaf Aziz (Market analysis dashboard)
- Jason Kolker (PyBroker algo trading)
- Syed Shahriar (Genetic algorithm/LSTM trading)
- Ukasz Wojtow (Algo-Trading Software)
- Daniel Ruskin (Algorithmic trading pipeline)
- Finn Lancaster (Kronos trading framework)
- Frank Scheffold (StrateQueue backtesting/live trading bridge)
- Hermes Agent (TradingSpy backtesting agent)
- Lukas Steinbrecher (Bayesian Kalman filter pairs trading)

All prospects inserted successfully using the exact user-requested DB pattern.
See `references/session-2026-09-02-forex-show-hn.md` for original verified workflow.