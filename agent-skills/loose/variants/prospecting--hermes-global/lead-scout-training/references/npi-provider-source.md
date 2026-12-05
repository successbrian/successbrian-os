# NPI Healthcare Provider Scraper

## Source
**NPI Registry API** — `https://npiregistry.cms.hhs.gov/api/?version=2.1`
No auth. Public. Every licensed US healthcare provider.

## Coverage
Physicians, chiropractors, dentists, nurses (NP, RN, LPN), PT/OT, massage therapists, acupuncturists, nutritionists, dietitians, pharmacists, optometrists, psychologists, social workers, midwives.

## API
```
GET /?version=2.1&state=MN&city=edina&taxonomy_description=physician&limit=50&skip=0
```
Returns JSON: name, credentials, specialty, address, phone, NPI, taxonomy.

Rate limit: ~1K queries/day/IP. Paginate with `skip`.

## Yield (confirmed)
| City | Types | Leads |
|------|-------|-------|
| Edina, MN | 17 types | 2,098 |
| Minneapolis | 17 types | ~5,000 |

## Script
`scripts/shared/npi-provider-scraper.py`
```bash
python3 npi-provider-scraper.py --city edina --limit 100
```
Tags: `source = 'npi_individual_{city}'` or `'npi_provider_{city}'`

## Limitations
- No emails in response — only phone + address. Needs MSV enrichment.
- Rate limited. For bulk: NPPES monthly file (1GB zip, SPA download page).
- Some org-only results (no individual name).

## Church Directories (Explored)
All HTTP 200, but HTML pages only — no bulk data. A crawl-based scraper needed. Lower priority than NPI.

Sites found: ELCA, LCMS, Mpls Synod, MN Baptist Convention, US Churches MN, CLCLutheran. See search-pastors.py for the full list.
