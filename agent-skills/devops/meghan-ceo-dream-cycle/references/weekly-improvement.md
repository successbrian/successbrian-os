# Weekly Self-Improvement Engine

Location: `scripts/weekly_improvement.py` in altair profile
Cron: `altair-weekly-improvement` (0 3 * * 0, no_agent=true)

## Purpose

Analyzes grading quality weekly, finds unpatterned listing clusters, flags false positives, and suggests new MARKET_VALUES entries for the grading engine.

## Analysis performed

1. **Unpatterned clusters** — scans category-fallback listings for common title patterns that should have real market values (e.g., "Dell Optiplex 7040" appearing 50x without a pattern). Extracts brand+model combos using regex.

2. **False positives** — identifies pattern-matched items that are likely overvalued:
   - Old Mac Minis (2011-2015) with $900 market value → real value $50-150
   - Old Mac Pros (pre-2013) with $900 market value → real value $100-300
   - Empty boxes matching hardware patterns

3. **Trending** — reads `altair.ecosystem_health` for 7-day pattern match rate trend (improving/declining/stable)

## Output

Actionable suggestions in priority order:
- New MARKET_VALUES patterns to add
- False positive fixes (year-based depreciation, exclusion filters)
- Trend direction with current vs week-ago rates
