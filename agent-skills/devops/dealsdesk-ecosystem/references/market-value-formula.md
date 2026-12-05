# Market Value Formula — DealsDesk Grading Engine

## Time-Weighted Moving Average (TWMA)

```
V = Σ(Price_i × Weight_i) / Σ(Weight_i)
```

Recent sales weighted higher. Subtract 15% as liquidity buffer.

## Condition Multipliers

| Condition | Multiplier |
|-----------|-----------|
| Tested/Working (Baseline) | 1.0x |
| Excellent/Mint/Retail Box | 1.15x |
| Fair/Scratches/Cosmetic Only | 0.85x |
| For Parts/Defective | 0.3-0.4x |

Assign condition tag from listing title/description. Auto-apply multiplier.

## Listing Thresholds

| Count | Reliability |
|-------|------------|
| <3 | Too much noise, random outliers |
| 3-10 | Directional pricing, decent estimate |
| >10 | Statistical — can calculate stddev, filter anomalies |

## Refresh Cadence

| Category | Frequency | Reason |
|----------|-----------|--------|
| GPU prices | WEEKLY | Highly volatile, crypto-sensitive |
| Workstations/General | MONTHLY | Enterprise market is "sticky" |
| Top 10 active items | WEEKLY | Highest velocity listings |
| Everything else | MONTHLY | Stable market |

## Verification Rules

DealsDesk is the PRECISION CHECKER. Altair generates ideas — DealsDesk verifies with hard data.

- Every market value suggestion from Altair must be cross-referenced against eBay sold prices
- Use ebaysdk Python library with eBay Finding/Trading API (free for our volume)
- Craigslist RSS feeds for comps (official, unblocked, free)
- Reddit r/hardwareswap for community pricing
- Minimum 10 sold listings to establish reliable value
- "Kill" is the wrong frame — "figure out why" and "improve" (Brian, July 5, 2026)

## Price Data Sources (in order of trust)

1. Brian's actual purchases (verified=true in altair.hardware_price_history)
2. eBay sold listings (API via ebaysdk)
3. Reddit r/hardwareswap recent sales
4. Current Craigslist asking prices (discount 15-20% for negotiation)
5. Web search / retail listings (verified=false, flag as estimate)
