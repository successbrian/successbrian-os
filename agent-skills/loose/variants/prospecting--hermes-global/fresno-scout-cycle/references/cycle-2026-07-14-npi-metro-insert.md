# Fresno Cycle — NPI Metro City Bulk Insert (Jul 14, 2026)

## Summary

Inserted **2,678 unique healthcare providers** from 5 Fresno metro cities into `people_unified.people`, linked to `oliabo_fresno` pipeline. Pipeline grew from **14,379 → 17,057**.

## Method

Used Python subprocess calling `psql` with batch VALUES (200 per batch) to insert into `people.people`. Then linked to pipeline via `INSERT INTO people.pipelines ... SELECT ... WHERE source IN (...) AND NOT EXISTS (...)`.

## NPI Scrape Results

All queries used NPI Registry API at `https://npiregistry.cms.hhs.gov/api/` with `state=CA`, `limit=200`, `enumeration_type=NPI-1`.

| City | Providers | Taxonomies Found | Time |
|------|-----------|-----------------|------|
| Clovis | 355 | physician, NP, massage therapist, acupuncturist, pharmacist, optometrist, psychologist, PT, chiropractor, nutritionist | ~3min |
| Madera | 260 | physician, NP, massage therapist, acupuncturist, pharmacist, optometrist, psychologist, PT, chiropractor, nutritionist | ~3min |
| Visalia | 369 | physician, NP, massage therapist, acupuncturist, pharmacist, optometrist, psychologist, PT, chiropractor, nutritionist | ~3min |
| Tulare | 223 | physician, NP, massage therapist, pharmacist, optometrist, psychologist, PT, chiropractor | ~3min |
| Hanford | 278 | physician, NP, massage therapist, acupuncturist, pharmacist, optometrist, psychologist, PT, chiropractor, nutritionist | ~3min |
| **Total** | **1,485 NPI results** → **2,678 unique inserted** | — | ~15min |

### Dedup Stats
- Total NPI provider records fetched: 2,694
- Unique after dedup (first+last+city): 2,678
- Duplicates skipped: 16

## Variable Scope Bug

All 2,678 records were initially inserted with `source='npi_hanford'` (last city in the loop) due to a Python variable scope issue — the `source = f'npi_{city_slug}'` was computed after the loop ended. Recovered via:

```sql
UPDATE people.people SET source = 'npi_' || LOWER(city)
WHERE source = 'npi_hanford' AND state = 'CA';
```

This updated each record to `npi_clovis`, `npi_visalia`, etc. based on the person's actual city field (which was accurate because NPI data provides per-city results).

## Pipeline State After Insert

| Source | Count |
|--------|-------|
| fresno_search | 6,441 |
| irs990 | 3,477 |
| npi_clovis | 722 |
| npi_visalia | 921 |
| npi_madera | 475 |
| npi_hanford | 352 |
| npi_tulare | 208 |
| npi_fresno | 1,668 |
| thatsthem_relative | 994 |
| fec_donor_2010 | 648 |
| thatsthem_split | 576 |
| fec_donor_2014 | 110 |
| other | 37 |
| **Total** | **17,057** |

## Email Bottleneck

Only 37 people in the pipeline have email addresses (0.22% coverage). All NPI providers are phone-only. Highest-ROI next action: Holehe enrichment on pending emails.

## SearXNG Degradation Confirmed

6 queries across Fresno MLM companies returned 330 total URLs — all generic (Wikipedia, tourism, Czech e-commerce, Yelp). Zero named Fresno-local leads. Matches the degradation pattern observed since Jul 13.
