# CoinGecko Ingestion Notes
_2026-09-02 session_

## Key fields from `/v3/global`
- `data.market_cap_percentage` → dict of coin -> float dominance pct. Clean source for dominance.
- `data.total_market_cap` → dict keyed by currency code, not a single USD value.
- `data.total_volume` → dict keyed by currency code, not a single USD value.
- `data.market_cap_change_percentage_24h_usd` → scalar percent change.
- `data.volume_change_percentage_24h_usd` → scalar percent change.

## Pitfall
Do NOT blindly store every `total_market_cap.<currency>` or `total_volume.<currency>` entry. Those keys are currency codes like `aed`, `ars`, `vef`, `usd`. Storing them all creates junk macro rows with huge values.

## Rate limits
- Free tier is limited. A 429 may require a 60s+ wait before retry.
- The script sleeps 3s on 429 and retries once; that may still fail during sustained runs.

## Symbols to keep
btc, eth, sol, bnb, xrp, usdc, trx, steth, ada, kas, etc. Store only those relevant to the trading book + BTC/ETH/SOL dominance focus.
