# Fresno Scout Cycle — July 19, 2026 Execution

## NPI Fresno Metro Crawl Results

Ran fresh NPI crawl for Fresno metro cities (Fresno, Clovis, Madera, Visalia, Tulare, Hanford) × 17 wellness taxonomies.

| Metric | Value |
|--------|-------|
| Providers fetched | 6,376 |
| Providers inserted | 6,374 |
| Total npi_fresno_metro source | 24,550 (after existing + new) |

Taxonomy distribution (leads per specialty):

| Taxonomy | Count |
|----------|-------|
| pharmacist | 1,507 |
| social worker | 1,406 |
| physician | 1,335 |
| nurse practitioner | 1,272 |
| dentist | 1,200 |
| psychologist | 1,013 |
| physical therapist | 878 |
| Dietitian | 640 |
| chiropractor | 586 |

## msv_verified Source Contamination Verification

Re-checked the msv_verified source (67,552 records in pipeline):

| State | Count |
|-------|-------|
| CA | 67,502 |
| TN | 24 |
| NULL | 26 |

**Contamination:** 24 TN records (not the TX/NM contamination documented in skill). The msv_verified source is predominantly CA-focused with minimal contamination.

## Key Observations

1. **NPI Crawl Working:** Successfully inserted 6,374 new healthcare provider records. These are phone-only leads but represent high-quality wellness professionals in the target geography.

2. **Contamination Sources:** The primary contamination comes from irs990 (274 TX/NM/OH/SD/PA) and thatsthem_* sources (89 NM/TX/OH). These are national data sources with generic city names.

3. **Email Coverage:** 57,027 verified emails out of 111,225 total leads (51% coverage) — excellent for a metropolitan area prospecting effort.

4. **MLM Consultants:** Only 8 confirmed MLM consultants in the pipeline. This represents a gap for the Dream Big Fresno event targeting current/former network marketers.