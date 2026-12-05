# Revenue-First Hardware Procurement Pattern

## Core Principle
Hardware purchases must demonstrate revenue generation potential before capital commitment. Small experiments ($10-20) unlock larger purchases ($1,000+).

## The KVM Scraper Gateway Drug Pattern

### When to use:
- Leads are stuck (backlog > 10K)
- Scraper nodes are offline
- No active revenue stream from lead generation

### Steps:
1. **Deploy 5 KVM slices** ($10-15/mo) - disposable scrapers
2. **Process backlogged leads** - extract contacts, enrich profiles
3. **Achieve 3-5 signups** - validate conversion rate
4. **Calculate real revenue** - $25/signup + residuals for Oliabo
5. **Scale to next tier** - DGX Spark, EVO-X2, R740XD

### Example (July 2026):
- **41,666 leads stuck** in msv_queue (Foxtrot4 offline)
- **KVM ($10/mo)** processes 200/day = 7 weeks to clear
- **30 signups** = $750/month revenue (3.3% conversion)
- **$750/mo revenue** proves case for $4,500 DGX Spark

## Revenue Validation Formula

```
Monthly Revenue Potential = 
  Leads in backlog × Conversion rate (3.3%) × $25/signup
```

Example: 41,666 × 0.033 × $25 = $34,216 potential upfront + residuals

## Decision Matrix

| Hardware Tier | Trigger | Revenue Justification |
|---------------|---------|----------------------|
| KVM ($10-15/mo) | Any lead backlog | Unlocks stuck inventory |
| Systeme.io ($99/mo) | 5+ signups | Automates pipeline |
| EVO-X2 ($1,499) | $500/mo revenue | Training ROI justified |
| R740XD ($899) | Database bottleneck | 5x query performance |
| DGX Spark ($4,500) | 6+ signups | Grace Blackwell inference |

## Pitfalls to Avoid

1. **Buying before proving** - DGX Spark without signup validation is speculation
2. **Ignoring backlogs** - Existing leads are already paid for (discovery cost sunk)
3. **Over-engineering early** - Fancy hardware without revenue is shelfware
4. **Missing time sensitivity** - Document "X units available" in opportunity_mine

## Key Signals to Watch

- `msv_queue.pending` > 10K = immediate KVM action needed
- Foxtrot4 offline = lost processing capacity
- Training consuming inference CPU = pause until revenue flows
- DGX Spark availability limited = urgency flag required