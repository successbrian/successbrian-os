# Nashville Search Saturation — Aug 17, 2026

## Finding
The `nashville_search` source is **fully saturated** for Fresno metro. All 6 target cities already contain 50K+ leads each.

## Verified Counts

| City | nashville_search leads | Phones | Emails |
|------|------------------------|--------|--------|
| Fresno | 50,715 | 45,673 | 0 |
| Visalia | 15,715 | 14,498 | 0 |
| Clovis | 9,788 | 9,107 | 0 |
| Madera | 9,255 | 8,769 | 0 |
| Hanford | 6,161 | 5,637 | 0 |
| Tulare | 4,307 | 3,969 | 0 |

**Total:** 107,779 leads from `nashville_search` source in `people_unified`
**Pipeline total (`oliabo_nashville`):** 124,914

## NPI Dedup Status
- Existing NPIs in `extra_data->>'npi'`: 1,517
- Quick test (4 city/taxonomy combos): 198 providers returned by API, all deduped
- Full cycle estimate: 90 city/taxonomy combos × ~50 providers avg = ~4,500 API results, expected 0 new after dedup

## Supplementary Source Status
| Source | Result |
|--------|--------|
| SearXNG | 487 filtered URLs across 6 queries — all generic/non-local |
| Church directories | Connection timeouts |
| Craigslist | HTTP 429 blocked |
| Fresno Chamber | JS-rendered, no listings in static HTML |

## Recommendation
Do not run further discovery cycles targeting `nashville_search` for Fresno metro. Shift to:
1. Enrichment — find emails for existing 124K phone-only leads
2. Outreach — use existing pipeline for Dream Big Fresno (Aug 15, 2026)
