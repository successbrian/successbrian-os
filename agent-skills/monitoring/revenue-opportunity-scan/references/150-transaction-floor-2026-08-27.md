# Revenue Opportunity Scan — $150+/Transaction Floor Decision (Aug 27 2026)

## Decision Context

Brian explicitly rejected eBay/jawa.gg/Craigslist flipping as too low-margin during the Aug 27 session when reviewing the daily-deep-research queue. He stated:

> "I would prefer to find deals like matching funders to funding or similar... in general the potential to make $150 or more per transaction. I would not be able to make that much money finding buyers for ebay auctions, jawa.gg listings, craigslist listings."

## Impact on Revenue Scan

Every `match_buyers_sellers` finding pushed via `knowledge_bridge` from the 4x/day scan must now clear the **$150+/transaction floor**. The scan will filter findings before push:

| Acceptable ($150+ TX) | Reject (<$150 TX) |
|-----------------------|-------------------|
| Funding origination (1-2% on $100k-$2M = $1k-$20k) | Single GPU/board flips on eBay |
| SaaS affiliate CPA ($1k+ per placement) | Jawa.gg fake-comp "deals" |
| Bulk liquidation pallets ($400-$2k+ per lot) | Craigslist accessory flips |
| White-label retainers ($5k/month minimums) | Typo-sniper micro-margin finds |
| Commercial note sourcing (1-2% on $100k-$2M) | RAM/SSD single-unit arbitrage |

## Implementation

The revenue scan (cron `altair-revenue-scan-4xday`) now applies this filter when evaluating `marketplace_listings` Buy Score candidates and `deal_pipeline` DIDS-scored rows. Findings below $150 estimated transaction value are silently dropped — no KB push, no alert.

## Pitfall Added

Pitfall #11 added to `revenue-opportunity-scan` SKILL.md:
> **$150+/transaction floor (Brian, Aug 27 2026)** — Brian explicitly rejected eBay/jawa.gg/Craigslist flipping as too low-margin. Every `match_buyers_sellers` finding in the scan must target $150+ per deal: funding origination, SaaS affiliate CPA, bulk liquidation pallets, white-label retainers, commercial note sourcing. If a finding can't clear $150, it's noise — don't push it.

## Related

- `daily-deep-research` skill (devops) — same floor applies to the 4/day deep research idea queue
- `references/daily-deep-research-2026-08-27.md` — full build notes for the daily research system