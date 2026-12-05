# Blog Idea Ranking — Session 2026-09-20

> **Recompute before using any values here.** This is a first-pass session record, not a verified forecast.

## What Was Built

- `successbrian_os.blog_idea_scoring` — per-blog scoring table (0-100 per component, composite, rank, JSON factors)
- `successbrian_os.blog_idea_ranking` — view joining scoring back to `blog_ideas` and competitor data
- `/home/successbrian/scripts/blog_scoring_engine.py` — re-runnable scoring engine

## Scoring Formula (Default Weights)

| Component | Weight | Sub-factors (each normalized 0-25 or equivalent) |
|-----------|--------|--------------------------------------------------|
| Traffic Potential | 35% | keyword_depth, pipeline_maturity, winning_ratio, opp_quality |
| Affiliate Sales | 25% | payout_points, market_size, product_quality |
| Lead Generation | 20% | competitor_yield, keyword_volume, lead_capture |
| Ecosystem Leverage | 15% | monetization, launch_synergy, distribution |
| Execution Cost/Risk | 5% | (adjustment, not yet fully modeled) |

## Observed Results

| Rank | Blog Idea | Composite | Traffic | Affiliate | Leads | Ecosystem |
|------|-----------|-----------|---------|-----------|-------|-----------|
| 1 | Wellness Review Hub | 71.1 | 41.3 | 76.0 | 83.8 | 100.0 |
| 2 | Network Marketing Truth | 46.7 | 16.3 | 80.0 | 38.4 | 55.0 |
| 3 | MLM Reviews Hub | 44.5 | 16.4 | 65.0 | 38.4 | 70.0 |
| 4 | Simple MLM Life | 40.9 | 16.3 | 68.0 | 38.4 | 40.0 |
| 5 | Wellness Income Project | 39.1 | 16.3 | 62.0 | 38.4 | 40.0 |
| 6 | Supplement MLM Insider | 34.5 | 13.0 | 51.0 | 31.2 | 50.0 |

## Critical Data Boundaries

1. **`blog_ideas` is canonical** — not `blog_state`. `blog_state` contains architecture goals (Initiative 15) that must not appear in content rankings.

2. **Keyword inventory is thin** — only 11 of 15,145 keywords have `blog_id` assigned due to phrase format mismatches (Title Case in blog_keywords vs lowercase in keyword_inventory). The scores above reflect this sparse data.

3. **Component scores saturate for top blogs** — Blog #1 (Wellness Review Hub) has the most keywords (25), winning keywords, and a Store Credit payout. Blogs #2-6 have very similar keyword counts (13-16) and identical pipeline maturity (0). This compresses differentiation.

4. **No real traffic/affiliate/lead data** — these are model-relative scores, not forecasts.

## Known Limitations

- No search volume, CTR, or conversion data was available during this session. All traffic estimates are relative, not absolute.
- Affiliate sales scores use competitor monthly cost as a market proxy (weak signal, must be labeled).
- Lead generation scores assume keyword count correlates with lead potential (needs validation).
- Execution cost/risk factor is not yet implemented in the engine.
- Content pipeline maturity is 0 for blogs #2-6 because they have no blog_content_plan entries yet.

## Next Steps

1. Run keyword_inventory backfill with proper fuzzy matching to populate remaining 15,000+ blog_id mappings
2. Collect real traffic/affiliate/lead data from analytics sources
3. Implement execution cost/risk scoring factor
4. Add confidence levels per estimate
5. Tune weights based on Brian's strategic priorities
6. Connect scoring output to blog_manager decision pipeline

## Session Artifacts

- Database: `ecosystem_central`
- Tables: `successbrian_os.blog_idea_scoring`, `successbrian_os.blog_idea_ranking`
- Engine: `/home/successbrian/scripts/blog_scoring_engine.py`
- View: `successbrian_os.blog_idea_ranking`