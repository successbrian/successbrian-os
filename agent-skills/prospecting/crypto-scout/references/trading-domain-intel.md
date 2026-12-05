# Trading Domain Intelligence — Complete Source Map

All free data sources. All domains. Zero monthly cost.

## Crypto

| Source | Method | Data | Rate Limit |
|--------|--------|------|------------|
| CoinGecko | Free API | Prices, market caps, volumes, exchange data | 30 req/min |
| CoinMarketCap | Free API | Same, different source | 333 req/day |
| Etherscan | Free API | ETH transactions, wallets, contracts, tokens | 5 req/sec |
| Solscan | Free API | Solana transactions, tokens, programs | Free tier |
| Blockchain.info | Free API | BTC blocks, transactions, addresses | Free |
| Dune Analytics | Free SQL | On-chain data, custom dashboards | Free tier |
| X/Twitter | xurl (free tier) | Crypto Twitter narratives, influencer tracking | 1,500/mo |
| Telegram | Telethon MTProto | Pump groups, project announcements | Free |
| Discord | Self-bot or bot API | Project communities, dev updates | Free |

### Strategies
- **Momentum:** Memecoin pumps, narrative rotation
- **On-chain:** Whale tracking, smart money follows (Dune)
- **Arbitrage:** Cross-exchange price gaps (ccxt unified API)
- **Narrative:** AI coins, DePIN, RWA trends
- **Airdrop farming:** Protocol usage → token rewards

### Morpheus Questions
- Which narratives precede pumps? (48h lead time patterns)
- Which whale wallets are profitable to follow?
- Which Telegram signals are noise vs signal?
- Cross-exchange arbitrage windows (duration, magnitude)

---

## Forex

| Source | Method | Data | Rate Limit |
|--------|--------|------|------------|
| OANDA API | Free tier | Real-time quotes, historical, spreads | 20 req/sec demo |
| ForexFactory | Web scrape | Economic calendar, news, forum sentiment | Polite rate |
| FRED API | Free key | Interest rates, GDP, employment, inflation | 120 req/min |
| BLS API | Free, no key | Employment, CPI, PPI, wage data | Free |
| COT Reports | CFTC.gov | Commitment of Traders (institutional positioning) | Weekly |
| Central Banks | Web scrape | FOMC, ECB, BOJ, BOE statements | Polite rate |
| X/Twitter | xurl | @ForexLive, @FXstreetNews | 1,500/mo |

### Strategies
- **Carry trade:** Borrow low-yield, buy high-yield (rate differentials)
- **News spike:** Trade NFP/FOMC/non-farm reaction
- **Correlation:** Pairs that move together (AUD/NZD, EUR/CHF)
- **Mean reversion:** Oversold/overbought on DXY
- **Session overlap:** London/NY volatility windows

### Morpheus Questions
- Which economic releases move which pairs? By how many pips?
- Average spike duration per release type
- Which correlation pairs are breaking down?
- COT positioning vs subsequent price moves

---

## Options

| Source | Method | Data | Rate Limit |
|--------|--------|------|------------|
| Yahoo Finance | yfinance Python lib | Options chains, IV, greeks, OI | Free, polite |
| CBOE | Free delayed data | VIX, put/call ratios, term structure | 15-min delay |
| Market Chameleon | Free tier | IV rank, unusual options flow | Free tier |
| SEC EDGAR | Free API | Insider hedging (Form 4), buybacks | Unlimited |
| Nasdaq | Free API | Dividend history, ex-div calendar | Free |
| X/Twitter | xurl | Unusual whales, flow alerts | 1,500/mo |

### Strategies
- **Covered calls:** Own stock, sell OTM calls (income). 0.15-0.25 delta, 30-45 DTE.
- **Poor man's covered call:** Deep ITM LEAP (0.80 delta) + short OTM (0.20 delta). Lower capital.
- **Cash-secured puts:** Get paid to buy dips. Sell puts on stocks you want at prices you'd pay.
- **Strangles:** Sell OTM put + OTM call (range-bound). 0.10-0.15 delta each side. 45 DTE.
- **Straddles:** Buy ATM put + call (volatility play). Earnings, binary events.
- **Iron condors:** Defined risk, high probability. Sell put spread + call spread.
- **Calendar spreads:** Sell near-month, buy far-month. Time decay harvesting.
- **Earnings plays:** Sell premium into IV spike, buy back after IV crush.

### Morpheus Questions
- Optimal strike/delta per underlying for each strategy
- IV percentile entry/exit thresholds
- Earnings IV crush magnitude per ticker (historical)
- Win rate per strategy per market regime (VIX level buckets)

---

## Gold

| Source | Method | Data | Rate Limit |
|--------|--------|------|------------|
| Kitco | Free API | Spot prices, historical | Free |
| FRED | Free API | Real yield rates (TIPS), DXY | 120 req/min |
| CME/COMEX | Web scrape | Futures, open interest, inventory | Polite |

### Strategies
- **DXY inverse:** Short dollar = long gold. 0.73 correlation historically.
- **Real yield:** TIPS rates down = gold up. Primary fundamental driver.
- **Central bank flow:** Follow buying patterns (China, India, Russia).
- **Seasonal:** September/January strength. March/April weakness.
- **Technical:** 200-day MA bounces, Fibonacci on pullbacks.

---

## Oil

| Source | Method | Data | Rate Limit |
|--------|--------|------|------------|
| EIA API | Free key | Weekly crude inventory, production, refining | Free |
| Baker Hughes | Web scrape | Rig count (weekly) | Polite |
| OPEC | Monthly reports | Production quotas, outlook | Monthly PDFs |
| FRED | Free API | SPR levels, WTI/Brent spread | 120 req/min |

### Strategies
- **Inventory surprise:** EIA report vs API estimate divergence
- **OPEC headline:** Cut/increase announcement → immediate move
- **Seasonality:** Summer driving demand, winter heating oil
- **Crack spread:** Refinery margin (crude vs gasoline/heating oil)
- **Contango/backwardation:** Futures curve structure

---

## Dividend Stocks

| Source | Method | Data | Rate Limit |
|--------|--------|------|------------|
| Nasdaq | Free API | Dividend history, yield, ex-div calendar | Free |
| SEC EDGAR | Free API | Payout ratio (from 10-K/Q), buyback authorization | Unlimited |
| Yahoo Finance | yfinance | Yield, payout ratio, DGR history | Free |
| Seeking Alpha | RSS | Dividend articles, analysis | RSS feed |

### Strategies
- **Dividend capture:** Buy before ex-date, sell after (captures dividend)
- **DRIP compounding:** Reinvest → compound → 20-year snowball
- **Yield on cost:** Buy dips to increase personal yield. "$1 dividend on $20 cost = 5% yield on cost"
- **Dividend growth:** Companies raising dividends 10+ consecutive years (aristocrats)
- **Tax-advantaged:** Qualified dividends in taxable accounts (0-20% vs ordinary income)
- **Sector rotation:** Utilities when rates fall, energy when inflation

---

## Cross-Domain Learning (Morpheus)

Patterns that transfer:

```
Affiliate Launch Timing → Options Earnings Timing
  "Tuesday 11AM launches convert 23% better" ≈ "Thursday PM earnings have larger IV crush"

Memecoin Momentum → SEO Trend Surfing
  "Narrative peaks 48h after first whale buy" ≈ "Keyword peaks 2 weeks after first major article"

Gold DXY Correlation → Competitor Pricing
  "Gold/DXY r=0.73" ≈ "Launch price drops when 3+ enter niche"

Options Flow → Crypto Whale Tracking
  "Unusual SPY put flow at 10:30" ≈ "Unusual ETH buy at 3am on DEX"
```

---

## Trade Journal Schema

```sql
pipeline.trade_journal (
    id SERIAL PRIMARY KEY,
    domain TEXT,           -- crypto, forex, options, gold, oil, dividends
    strategy TEXT,         -- covered_call, momentum, carry_trade, etc.
    ticker TEXT,
    direction TEXT,        -- long, short
    entry_price NUMERIC,
    exit_price NUMERIC,
    pnl_pct NUMERIC,
    pnl_dollar NUMERIC,
    entry_signal_source TEXT,
    exit_reason TEXT,
    market_regime TEXT,    -- bull, bear, sideways, volatile
    vix_level NUMERIC,
    dxy_level NUMERIC,
    held_duration INTERVAL,
    max_drawdown_pct NUMERIC,
    tags TEXT[],
    lessons_learned TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```
