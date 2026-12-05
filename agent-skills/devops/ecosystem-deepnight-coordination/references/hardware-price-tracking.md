# Hardware Price Tracking Reference

## Database Tables
- `altair.hardware_targets` — what we're tracking (27 items: mini PCs, servers, RAM, GPUs, switches, UPS)
- `altair.hardware_price_history` — every price check recorded with vendor, date, on_sale flag
- `altair.hardware_prices` — legacy quick-lookup (being migrated to price_history)

## Key Prices (Verified Purchases Only)
| Item | Price | Source |
|------|-------|--------|
| K11 barebones | $469 | Brian purchase |
| 96GB DDR5 (2x48GB) | $699 | Brian purchase (Bravo) |
| 1TB NVMe | $65 | Brian purchase |

## DDR5 Reality (July 2026)
- No relief until 2028. AI consuming >60% of DRAM supply.
- 128GB DDR4 = $200. 64GB DDR5 = $700. DDR4 wins 3:1 on capacity.
- Avoid used DDR5 — silent corruption risk.

## Research Cadence
- Morning bus report (6:30am) includes 3-5 prices to research during Idemia hours
- Brian researches on laptop, tells Altair → recorded in price_history
- DealsDesk 4-hour cycle checks for stale prices (>7 days)

## Never Guess
- Always use verified prices from `altair.hardware_price_history`
- Unverified prices flagged with `verified = false`
- When discussing hardware costs, query the table first
