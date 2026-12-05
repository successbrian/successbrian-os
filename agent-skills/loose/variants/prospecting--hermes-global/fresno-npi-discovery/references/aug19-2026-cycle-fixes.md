# Aug 19, 2026 — Fresno Search Cycle Results

## NPI Spot-Check
- 30 queries across 6 cities × 5 taxonomies (`chiropractor`, `nutritionist`, `dietitian`, `massage therapist`, `physician`)
- 606 providers fetched, **606 already exist** in `people_unified`
- **0 net-new** after cross-source dedup (`atlanta_search`, `nashville_search`, `npi_fresno_metro`, `npi_atlanta`)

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
- High-score (≥50): 7,872
- With primary email: 2,107

## Recommendation
NPI discovery fully saturated. Pivot to enrichment of existing leads or non-cron manual research.
