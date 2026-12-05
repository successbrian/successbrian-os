# NPI Healthcare Provider Scraping — Lead Source
Discovered June 11, 2026. The NPI Registry API (`npiregistry.cms.hhs.gov`) lists every licensed healthcare provider in the US — physicians, chiropractors, dentists, nurses, massage therapists, acupuncturists, nutritionists, pharmacists, etc. Free, public, no auth.

**Why high-value:** Unlike obituaries (deceased), these are living health/wellness professionals with names, specialties, addresses, and phones.

## API
`GET https://npiregistry.cms.hhs.gov/api/?version=2.1&state=MN&city=edina&taxonomy_description=chiropractor&limit=50&skip=0`

Returns: full_name, credentials, specialty, address, phone, NPI, status.

## Provider Types to Search
physician, chiropractor, dentist, nurse practitioner, registered nurse, licensed practical nurse, physical therapist, occupational therapist, massage therapist, acupuncturist, nutritionist, dietitian, pharmacist, optometrist, psychologist, social worker, midwife.

## Results (June 11)
Edina, MN: 2,098 providers in ~3 minutes across 17 types.

## Limitations
- **No emails** — needs MSV enrichment for contact info
- Rate limited (~1K queries/day/IP)
- Phone numbers are practice lines, not personal

## Script
`~/scraping-tools/scripts/shared/npi-provider-scraper.py`
Usage: `python3 scripts/shared/npi-provider-scraper.py --city edina --limit 100`
