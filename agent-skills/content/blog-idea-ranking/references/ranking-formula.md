# Blog Idea Ranking Formula — Reference

## Current Scoring Constants

Normalization maxima were derived from observed data in this session and should be recomputed when inputs change.

| Constant | Value | Source |
|----------|-------|--------|
| MAX_KW | 25 | Maximum blog_keywords count (Wellness Review Hub) |
| MAX_COST | 300.00 | Maximum competitor monthly cost (Isagenix) |
| MAX_YIELD | 4 | Maximum competitor lead_yield (MoreMito) |
| MAX_OPP | 95 | Maximum keyword_inventory opportunity_score |

## Factor Definitions

### Traffic Potential (0–100)
- `keyword_depth = (keyword_count / MAX_KW) * 25`
- `pipeline_maturity = (published*3 + drafted*2 + planned*1) / (total_plan*3) * 25` (0 if no plan)
- `winning_ratio = (winning_keyword_count / keyword_count) * 25` (0 if no keywords)
- `opp_quality = (avg_opportunity_score / MAX_OPP) * 25`
- Traffic = sum of all four sub-components

### Affiliate Sales (0–100)
- `payout_quality`: Store Credit=35, Commission=25, Retail=20, None=5
- `market_size = (monthly_cost / MAX_COST) * 30`
- `product_quality = quality_score * 25`
- Affiliate = sum of all three sub-components

### Lead Generation (0–100)
- `yield_points = (lead_yield / MAX_YIELD) * 40` (0 if no yield)
- `keyword_volume = (keyword_count / MAX_KW) * 30`
- `lead_capture`: pipeline maturity (if plan exists) OR keyword_potential (if no plan)
- Leads = sum of all three sub-components

### Ecosystem Leverage (0–100)
- `monetization`: same as payout_quality above
- `launch_synergy`: review niche=30, MLM niche=15, other=5
- `distribution`: flagship blog=30, MLM niche=15, other=10
- Ecosystem = sum of all three sub-components

### Execution Cost/Risk (0–100, inverse)
- Lower cost = higher score
- Document assumptions; not currently computed as a separate factor in the base script but reserved for future expansion

## Composite Formula

`composite = traffic * 0.35 + affiliate * 0.25 + leads * 0.20 + ecosystem * 0.15`

## Verification Checklist

Before trusting a ranking output:

1. Confirm `public.blog_ideas` contains the expected rows.
2. Confirm `public.competitor_profiles` links correctly to each idea.
3. Confirm `blog_keywords` and `keyword_inventory` linkage is current.
4. Confirm normalization constants reflect current data maxima.
5. Confirm `successbrian_os.blog_idea_scoring` has a row per blog idea.
6. Check for nulls or zero-destination artifacts in factor columns.
7. Validate that composite scores match the sub-factor weighted sum.

## Known Data Gaps

- `keyword_inventory` has 15,145 rows but only 11 are linked to blog ideas via `blog_id`.
- `content_ideas` (110 rows), `deep_research_ideas` (148 rows), and `opportunity_mine` (57 rows) exist as broader idea pools but are not yet surfaced into `public.blog_ideas`.
- The base engine in `/home/successbrian/scripts/blog_scoring_engine.py` currently scores only canonical blog_idea rows.
- Traffic, revenue, and lead scores are modeled estimates, not observed forecasts.
