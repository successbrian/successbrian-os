# Market Valuation Formula — DealsDesk Grading Engine

## Pro Formula: Time-Weighted Moving Average (TWMA)

```
V = Σ(Pi × Wi) / ΣWi

Where:
  Pi = price of listing i
  Wi = time-decay weight (recent sales weighted higher)
```

## Liquidity Buffer
Subtract 15% from average sold price. This ensures margin even if market dips.

## Condition Multipliers
- Tested/Working (baseline): 1.0x
- Excellent/Mint/Retail Box: 1.15x
- Fair/Scratches/Cosmetic: 0.85x
- For Parts/Defective: 0.3x – 0.4x

Assign condition tag from listing title/description, auto-apply multiplier.

## Reliability Thresholds
- <3 sold listings: too much noise, unreliable
- 3–10 sold listings: directional pricing, decent estimate
- 10+ sold listings: statistical reliability, can calculate stddev

## Refresh Frequency
- GPU prices: WEEKLY (volatile, crypto-sensitive)
- Workstation/general hardware: MONTHLY (sticky enterprise market)
- Top 10 most active items: weekly regardless of category

## Data Sources
- eBay Finding API via ebaysdk Python library (free, structured JSON)
- Reddit r/hardwareswap (most accurate community pricing)
- PriceCharting.com methodology reference
- GovDeals RSS feeds (untapped second source)

## Architecture
- Rule-based engine for base value calculation
- ML model (specialist classifier) for liquidity/sell-speed prediction
- Hybrid: rules calculate value, ML predicts WHEN to buy
