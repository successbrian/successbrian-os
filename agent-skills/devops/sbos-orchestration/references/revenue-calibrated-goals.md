# Revenue-Calibrated Goals

## Established: Jul 30, 2026 | Updated: Aug 31, 2026

## Principle

Every goal wired into SBOS has a dollar figure. Lyra reports revenue gaps, not throughput numbers. The goal costing the most money gets fixed first.

## Goal Template

```json
{
    "goal_id": 47,
    "title": "Vera Enrichment Engine",
    "metric": "vera_enrich_completed",
    "target": 500,
    "window": "1 hour",
    "revenue_impact": "$100K/mo at target",
    "revenue_at_50pct": "$60K/mo",
    "max_stale": "2 hours",
    "alert_if_below": 0.5
}
```

## Active Daily Goals (Aug 31, 2026)

| Goal ID | Name | Daily Target | Monthly | Dollar Value | Revenue Type |
|---------|------|-------------|---------|--------------|--------------|
| `oliabo` | Oliabo Signups | 1 signup | 30 | $27.50/day ($825/mo) | 25% lifetime commission |
| `gotbackup` | Got Backup Signups | 2 signups | 60 | Binary volume (MLM) | Personal tree volume |
| `dealsdesk` | DealsDesk Net Profit | $333/day | $10,000/mo | $333/day | Net flipping profit |
| `ts-leads` | TS Leads to Funnel | 20 leads | 600 | Funnel feeder | Drives GHT/GBU/Oliabo |
| `ght-buyers` | GHT Buyers | 4 buyers | 120 | $225/day ($6,750/mo est) | $25/$125 tiers, 80/20 split |
| `cfcrm-trials` | CFCRM Trials | 4 trials | 120 | Lead magnet hook | Personal project |

### Oliabo Revenue Correction

**Wrong:** $3,300 MRR (full subscription value)
**Right:** $825/mo (25% lifetime commission on personally-referred sales)
- Verified from OLIABO_OUTREACH_BLUEPRINT.md in AnythingLLM
- Comp plan: 25% on personally referred sales, lifetime, no cookie limit
- Source: "Oliabo offers a 25% commission on personally referred sales"

## Lyra Alert Format

When output drops below threshold, Lyra reports:

```
Vera at 300/hr (60% of 500 target)
Revenue impact: -$1,333/day projected
2-day trend: down 12% from Tuesday
```

Not: "Vera throughput low" or "Vera service status: warning."

## Calibration Chain

```
$10,000/month target
  → per-stream breakdown
    → per-pipeline throughput requirement
      → "Vera: 500 enrichments/hour"
```

## Revenue Verification Requirements

**ALL revenue numbers must come from live DB queries:**
- Oliabo: `SELECT COUNT(*) FROM lead_scraper.oliabo_leads WHERE status IN ('converted','signup','active')`
- DealsDesk: `SELECT SUM(sale_price - purchase_cost - fees - shipping) FROM ecosystem_central.pallet_flips WHERE sold_at IS NOT NULL`
- GotBackup: Verify table name in leads_db, count signup_date = THIS_MONTH
- GHT: Verify table in trafficstreemz schema, count ght_purchase_date = THIS_MONTH, split by tier
- Never assume revenue without querying the actual tables first.