# Free Market Data Source Probe Results
_Last probed 2026-09-02_

## CoinGecko free tier — RELIABLE
- `GET /v3/simple/price?ids=...&vs_currencies=usd&include_24hr_change=true&include_7d_change=true&include_market_cap=true`
  - Returns price, change_24h, change_7d, market_cap per coin. Works for all 9 priority coins.
- `GET /v3/global` — works for dominance + USD totals. Schema:
  - `data.market_cap_percentage` → dict coin -> float pct (clean, btc/eth/sol/bnb/xrp/usdc/trx/steth/figr_heloc)
  - `data.total_market_cap.usd` → scalar USD total
  - `data.total_volume.usd` → scalar USD total
  - `data.market_cap_change_percentage_24h_usd` → scalar pct change
  - `data.volume_change_percentage_24h_usd` → scalar pct change
  - `data.total_market_cap` and `data.total_volume` (without `.usd`) are currency-keyed dicts — DO NOT iterate.
- `GET /v3/coins/{id}/ohlc?vs_currency=usd&days=7` — works for backtest data
- `GET /v3/coins/{id}/market_chart?vs_currency=usd&days=30` — works for charting
- Rate limit: 429 on sustained calls. Sleep 60s+ before retry. Demo key has stricter limits than registered free key.

## alternative.me Fear & Greed — RELIABLE
- `GET https://api.alternative.me/fng/?limit=1&format=json`
- Returns: value (0-100), value_classification (Extreme Fear / Fear / Neutral / Greed / Extreme Greed), timestamp
- No rate limits observed at the 4x/day cron cadence.
- Sample 2026-09-02: value=63, classification=Greed

## Frankfurter ECB forex — RELIABLE
- `GET https://api.frankfurter.app/latest?from=EUR&to=USD`
- ECB daily rates. No key required. No rate limits observed.
- Coverage: 30+ fiat pairs, ECB reference rates.
- Limitation: daily granularity only, no intraday.

## exchangerate-api.com — RELIABLE with caveat
- `GET https://api.exchangerate-api.com/v4/latest/USD`
- Free tier returns USD-based rates for ~160 currencies.
- Has deprecation warning: "WARNING_UPGRADE_TO_V6" in response — v4 may be deprecated.
- Plan: migrate to Frankfurter or registered Frankfurter account when v4 dies.

## Twelve Data demo — PARTIAL
- `GET https://api.twelvedata.com/quote?symbol=EUR/USD&apikey=demo` → works
- `GET https://api.twelvedata.com/quote?symbol=USD/JPY&apikey=demo` → works
- `GET https://api.twelvedata.com/quote?symbol=GBP/USD&apikey=demo` → 401 (demo key restricted)
- `GET https://api.twelvedata.com/quote?symbol=NDX|DJI|SPX|VIX|DXY|XAU/USD|XAG/USD|USOIL&apikey=demo` → 401 ("demo key only for initial familiarity")
- Implication: paid key needed for full coverage. ~$5-10/month gets full US equity + commodity + VIX coverage.

## Alpha Vantage demo — BROKEN for our use
- `GET https://www.alphavantage.co/query?function=GLOBAL_QUOTE&symbol=NDX&apikey=demo` → 200 but empty body
- Implication: needs registered free key. 25 req/day limit even with free key — too low for our 4x/day cron cadence.

## Stooq — UNUSABLE
- `GET https://stooq.com/q/d/l/?s=^ndx&i=d` → 200 but returns HTML with JS bot challenge, not CSV
- Implication: would need Playwright + browser headers. Not worth the engineering.

## FRED (St. Louis Fed) — NEEDS KEY
- `GET https://api.stlouisfed.org/fred/series/observation?series_id=DTWEXDGS&api_key=demo&file_type=json` → 404
- Implication: free key registration required; URL format different from probe.

## metals.dev / commodities-api.com — NEEDS KEY
- Both return 401 on demo/unkeyed requests.
- Implication: paid key needed for gold/silver/oil real-time.

## Net decision
- **Build now with what works:** crypto prices + dominance + Fear & Greed + ECB forex + Twelve Data demo (EUR/USD, USD/JPY). Enough to build FX-driven regime classifier, crypto-vs-FX correlation, and a basic cross-asset dashboard.
- **Add later when budget allows:** Twelve Data paid (~$5-10/month) unlocks NASDAQ/DOW/VIX + gold/silver/oil. Then build the full cross-asset macro layer with regime detection + correlation engine.
- **Don't waste time:** don't try to get free sources for indices/commodities. They don't exist in a scrapeable, no-key form. Pivot to paid or skip.
