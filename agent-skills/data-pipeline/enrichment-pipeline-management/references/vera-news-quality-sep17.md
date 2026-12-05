# Vera News Intelligence — Entity Quality Assessment (Sep 17 2026)

## Run Summary
- **Date**: 2026-09-17 08:14 UTC
- **News items**: 424 (stock_investing=363, crypto=45, ai=16)
- **People extracted**: 398 (pattern matching), 15 inserted as NEW
- **Companies extracted**: 10, 9 inserted as NEW (1 Wickes Group plc duplicate)
- **SearXNG verification**: 0 emails for all entities

## People Quality Breakdown (15 inserted)

### Garbage — Financial Headline Fragments (14 records):
IDs 290642041-290642055 minus Federico Variola. Patterns: "Needs To Pull", "Hat For This", "To Work", "Sell On Persistent", "Execution And Supply", "Chain Issues", "The Fed Just", "Made This Much", "Growth Hits Joint", "Highest Since Mid", "Driving Upside Potential", "Win The", "Buy It Not", "To Lose" — all headline fragments, not people.

### Real Person (1 record):
Federico Variola (ID 290631929) — only valid person extracted.

## Companies Quality Breakdown (9 inserted)
- Real: Anavex Life Sciences Corp, McMoRan Inc, DocGo Inc, COMPASS Pathways plc, Kier Group plc, FTAI Aviation Ltd, Tracsis plc, McBride plc
- Garbage: "The group" (generic phrase)

## Root Cause
daily_brief_news feed shifted to ~85% stock_investing. Financial headlines "[Capitalized] [Capitalized]" match entity extraction regex. EXCLUDE_TERMS does not cover financial jargon.

## Recommended EXCLUDE_TERMS Additions
Growth Hits, Hits Joint, Drives Upside, Win The, Buy It, To Lose, To Work, On Persistent, Made This Much, Since Mid, Don't Miss, Keeps The, Moving Their, Record Occupancy, Can It Keep, Business Struggling

## Recommended First-Name Quality Gate
Reject: Growth, Record, Historic, First, Driving, Made, Win, Buy, Sell, To, The, And, For, On, In, Up, Down, Needs, Hat, Work, Persistent, Supply, Issues, Joint, Mid, Potential, Not, Lose, Can, It, Just, Their, Don, This

## Verification
Run scripts/verify-news-entity-quality.py after each pipeline run. Healthy threshold: <30% garbage first names.
