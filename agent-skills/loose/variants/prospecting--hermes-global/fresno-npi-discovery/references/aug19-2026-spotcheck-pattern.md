# Aug 19, 2026 — Fresno Search Cycle Results (Supplement)

## NPI Spot-Check (Lightweight Saturation Verification)
- **Spot-check:** 3 cities × 2 taxonomies (`chiropractor`, `nutritionist`) → 197 fetched, 186 existing, **0 net-new** (94.4% dup rate) → **saturated**
- **Earlier spot-check:** 30 queries across 6 cities × 5 taxonomies → 606 providers fetched, **606 already exist**, **0 net-new**
- **Conclusion:** `atlanta_search` / `oliabo_atlanta` pipeline fully saturated for NPI in Fresno metro.

## extra_data Pitfall
- `people.people.extra_data` is `jsonb` containing MSV enrichment data, NOT NPI metadata
- `WHERE p.extra_data LIKE '%npi%'` fails: `ERROR: operator does not exist: jsonb ~~ unknown`
- Use source tags to identify NPI-linked records, not `extra_data` content

## Business-Name Suspects Found
- 16 records in `oliabo_atlanta` pipeline have brand/business names as first/last names
- Examples: `Really Fitness`, `Coalinga's Gold Star Wellness`, `Warrior Fitness`, `Olympus Fitness`
- Flag for cleanup — not real person leads

## Cron-Mode Source Availability
All non-NPI sources tested in cron mode returned zero actionable leads:

| Source | Result |
|--------|--------|
| Web search | Generic tourism results, no local wellness/MLM contacts |
| WhoDoYou | Empty |
| Fresno Chamber | 404 |
| Yelp/Healthgrades | JS-rendered / blocked |
| Craigslist | Bot-blocked |
| Meetup | Event names only, no contacts |
| Legacy.com sitemaps | Pages JS-rendered Next.js |
| Church/school staff dirs | Empty / 404 |
| Direct business websites | Empty / JS-rendered |

## Pipeline State (atlanta_search / oliabo_atlanta)
- CA Fresno metro: 56,264
- Total oliabo_atlanta pipeline: 57,249
- High-score (≥50): 7,971
- With primary email: 27,884
- Without email: 54,263
- Business-name suspects: 16

## Recommendation
NPI discovery fully saturated. Pivot to enrichment of existing leads or non-cron manual research.
