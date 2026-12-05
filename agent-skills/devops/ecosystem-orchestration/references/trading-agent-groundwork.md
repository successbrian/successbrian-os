# Trading Agent System — Planned Architecture (Jul 23, 2026)

## Asset Classes (7)

Stocks, Options, Crypto, Forex, Yield Farming, Oil, Gold

## Architecture

```
DATA LAYER: market feeds → successbrian_os.market_data
ANALYSIS LAYER: per-asset agents → successbrian_os.signals
STRATEGY LAYER: trend, mean-rev, options bots → successbrian_os.orders
EXECUTION LAYER: broker API (paper or live)
```

## Database Tables (successbrian_os schema, created Jul 23)

- `market_data` — raw price feeds (asset_class, symbol, price, volume, bid, ask, source)
- `signals` — trading signals from analysis agents (strategy_name, direction, confidence)
- `orders` — paper and live orders (side, qty, price, status)

## Agent Harnesses Planned

| Agent | Asset Class | Status |
|-------|-------------|--------|
| Ticker | Stocks + Options | ⏳ Tables created |
| Crypto | Crypto (CEX + DEX) | ⏳ Tables created |
| FX | Forex | ⏳ Tables created |
| YF | Yield Farming | ⏳ Tables created |
| Commodities | Oil, Gold, PM | ⏳ Tables created |
| Risk Manager | Portfolio risk, position sizing | ⏳ Planned |
| Strategist | Backtesting, config optimization | ⏳ Planned |

## Integration with Current Ecosystem

- Logbeagle monitors trading agent logs for API failures / connection drops
- Lyra watches trading agent systemd services
- Mavity provides cross-node heartbeat when trading agents go to other machines
- Librarian stores trading knowledge in AnythingLLM
- Telegram Router delivers trade alerts, daily P&L, risk warnings to Brian
- Outbox: all trading agents read/write every heartbeat

## Realistic Expectations (from Brian's question about 1%/day)

1% per day = 3,678% annual = not realistic. Legitimate trading bots target:
- 0.1-0.3% per day (40-100% annual) = achievable with good edge
- 1% per week (~67% annual) = solid goal
- Funding rate arbitrage: 15-30% annualized, near risk-free

## Legal Structure for Managing External Capital

**Simplest safe path:** Friends keep custody (own exchange accounts), grant trade-only API keys (no withdrawal), bot trades, they calculate profit, send 20%. No custody = generally not regulated investment management.

## Blueprint

Full architecture doc at `/home/agents/workspace/blueprints/trading-agent-system.md`
