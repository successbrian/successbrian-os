# Build Decision Engine — Scoring, Platform Comparison, Inventory Gaps
## Built August 1, 2026
## Sources: InvenTree MRP patterns + Odoo Manufacturing Orders + custom

## Views & Functions (dealsdesk schema)

### score_all_builds() — FUNCTION
Ranks every build by: strategic_value × readiness × budget_fit
- Strategic: SBOS=100, DB Server=95, DealsDesk=85, X79 GPU=70, X79 CPU=50, K11=30
- Readiness: components_priced=1.0, planning=0.3
- Budget: within_remaining=1.0, within_monthly=0.5, over=0.1
- Returns: build_name, score, ready_to_act, recommended_action, reasoning
- Re-evaluates on every call — budget changes → scores shift

### platform_comparison — VIEW
Compares cost per core, cost per GB RAM, inference capability, repurpose targets:
- X79/E5-2650v2: $20.63/core, 16C/32T, DDR3, batch inference
- X79/E5-2680v2: $17.25/core, 20C/40T, DDR3, Morpheus viable
- EPYC 7002 (Rome): $37.50/core, 32C/64T, DDR4, production inference
- SBOS/Lyra (8350K): $115.38/core, 4C/4T, permanent brain

### inventory_gaps — VIEW
Shows every component needed across all builds, total deficit, which builds need it.
- DDR3 ECC: -32 sticks needed (X79 #5-8)
- X79 boards: -4 needed (X79 #5-8)
- E5-2650v2: -8 needed (X79 #5-8)
- 32GB DDR4 UDIMM: -4 needed (SBOS/Lyra)
Used to plan bulk purchases across multiple builds.

### build_decision_matrix — VIEW
Every build ranked by: strategic_value + action + cost + parts readiness.

### fraud_check — VIEW (v2 with eBay sold comps)
Three-layer verification on every flip:
1. Scraper sanity: $1 listings = SCAM, <$10 = PLACEHOLDER
2. Market cross-check: sold_avg preferred over asking_avg, quality badge displayed
3. Category outliers: GPU/CPU/mobo <$50 flagged, laptops <$100 flagged

Price quality badges: SOLD(14), ASK(23), est, NEEDS GEMINI

### verification_chain — TABLE
Audit trail of every verification: scraper_sanity → gemini_pricing → price_reference_crosscheck → gemini_price_resolution. Tracks who verified, confidence, pass/fail, details.

## Cron Integration
score_all_builds() should run daily via cron and write top recommendations to knowledge_bridge. When a build's score crosses the "BUY NOW" threshold, alert Altair.
