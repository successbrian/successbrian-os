# Forex Scout Session — Sep 16 2026 (Evening Cron Run)

## Results
- 4 new prospects (IDs 290629683, 290629685, 290629686, 290629692)
- DB count: 3,370 to 3,374 forex-scout people
- All 4 from Podcast RSS iTunes API; Show HN saturated

## New Prospects
- Cameron Fous | fous@iknk.com | Life of a Day Trader podcast host
- Adam Grimes | adam@adamhgrimes.com | Trader's Workshop author
- Trader Gl3n | tradergl3n@gmail.com | Forex education podcast (marginal - digit in name)
- Chris Martenson | ivor@peakprosperity.com | Peak Prosperity podcast/finance educator

## HN Algolia API Quirk (Sep 16 2026)
- tags=all or tags=programming in search URL -> 0 hits for ALL queries
- numericFilters=created_at_i%3E1727020800 -> 0 hits even without tag filter
- Working: https://hn.algolia.com/api/v1/search?query=forex&hitsPerPage=20 (no tags, no numericFilters)

## Key Findings
1. DB saturation at 3,374 - both HN and podcast RSS return only duplicates
2. HN Algolia tag filters non-functional - always omit tags parameter
3. HN Algolia date filters may be stale - omit or use earlier timestamps
4. Podcast RSS via iTunes is the only productive source when HN saturated
5. Saturation protocol: when both sources return 0 net-new, report SILENT

## Sources
- HN Algolia (no tags): https://hn.algolia.com/api/v1/search?query=forex&hitsPerPage=20
- iTunes: https://itunes.apple.com/search?entity=podcast&limit=10&term=mt4+trading
- DB: psql -h 127.0.0.1 -U successbrian -d people_unified
