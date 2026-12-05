# DealsDesk System Architecture — August 2026
## How the pieces fit together

## Data Flow

```
Craigslist/eBay Scraper
    ↓
flip_calculator (raw listings)
    ↓
fraud_check (auto-classify: SCAM/TOO GOOD/SUSPICIOUS/GOOD DEAL/CLEAN)
    ↓
Penny Pre-Verify (free: SearXNG → price_reference) → Gemini Verify (4am: read actual page)
    ↓
verification_chain (audit trail)
    ↓
deal_pipeline (NEW→CONTACTED→NEGOTIATING→WON/LOST)
    ↓
stream_revenue (per income stream P&L)
    ↓
transaction_journals (double-entry, zero-sum)
```

## System Components

| System | Tables | Status |
|--------|--------|--------|
| Build/MRP | builds, build_items, build_decisions, build_workloads, build_templates | LIVE |
| Pricing | price_reference, flip_calculator (ebay_sold/asking dual-track), verification_chain | LIVE |
| Financial | accounts (17), transaction_journals, transactions, budgets, stream_revenue | LIVE |
| CRM | contacts, supplier_crm, deal_pipeline, timeline_activity | LIVE |
| Outreach | outreach_campaigns, outreach_activities (DRAFT ONLY — Brian approves sends) | LIVE |
| Content | content_pipeline, video_ideas, seo_keywords, competitor_tracker | SEEDED |
| Scoring | score_all_builds(), platform_comparison, inventory_gaps, fraud_check | LIVE |
| Verification | daily_verification_queue, get_verification_batch(), record_verification() | LIVE |

## Three-Tier Verification Pipeline

1. **Penny Pre-Verify** (free, hourly): SearXNG search for eBay comps → populate market_value
2. **Gemini Verify** (4am, 10 credits/day): Read actual Craigslist page, compare to database
3. **Penny Monitor** (free, every 6hr): Check verified URLs still live, flag changes

Once verified: out of queue forever. Penny monitors daily.

## Income Streams (10, regrouped Aug 2026)

**BUILD-TO-SELL:** Gaming Builds, AI Appliances, Office/Home Systems
**MOVE MERCHANDISE:** Hardware Flipping, Pallet Flipping, Component Sales (bleed valve)
**CONTENT & SERVICES:** Social Media, Affiliate Sales, Consulting, Courses

## Key Decisions (Aug 1, 2026)

- All tables in `dealsdesk` schema, `ecosystem_central` database
- No markdown files — knowledge in AnythingLLM + databases
- Monthly budget: $1,600 shared pool, tracked in ecosystem_budget
- Outreach: drafts only, Brian approves all sends
- Pricing: every row needs source + date. Test data purged.
- Platform: X79 at $17/core vs EPYC at $37/core. Build X79 now, EPYC later.
