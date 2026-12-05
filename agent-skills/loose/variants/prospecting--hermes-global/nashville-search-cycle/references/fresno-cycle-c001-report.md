# Fresno Scout Cycle C001 — July 13, 2026

## Cycle Overview
First Fresno metro area prospecting cycle. Agent `oliabo-nashville` operating as Fresno Scout.

## Event Target
**Dream Big Fresno** — Saturday, August 15, 2026. Joe Morton (COO) speaking.

## Territory (75-mile radius)
Fresno, Clovis, Madera, Visalia, Tulare, Hanford, Sanger, Reedley, Selma, Dinuba, Porterville, Chowchilla, Kerman, Coalinga, Firebaugh, Mendota, Auberry, Prather, Shaver Lake, Lakeshore, Kingsburg, Orosi, Orange Cove, Parlier.

## Source: NPI Registry (Only Working Source at Scale)
**Yield: 4,100 wellness providers from 13 taxonomies**

### Taxonomy Breakdown
| Occupation | Count |
|------------|:-----:|
| Pharmacist | 781 |
| Social Worker, Clinical | 534 |
| Nurse Practitioner, Family | 418 |
| Physical Therapist | 293 |
| Social Worker | 236 |
| Nurse Practitioner | 211 |
| Optometrist | 146 |
| Psychologist | 394 (all subtypes) |
| Chiropractor | 128 |
| Dietitian, Registered | 114 |
| Occupational Therapist | 100 |
| Counselor | 91 |
| Registered Nurse | 66 |
| Others | 188 |

### City Distribution
| City | Leads |
|------|:-----:|
| Fresno | 3,677 |
| Clovis | 118 |
| Madera | 113 |
| Visalia | 36 |
| Chowchilla | 21 |
| Selma | 19 |
| Hanford | 17 |
| Others | 99 |

### Email Coverage: 0
NPI provides phone numbers only. Needs enrichment pipeline.

## Sources That Did NOT Work
- **DuckDuckGo (web_search)**: Confirmed useless for Fresno person discovery (returned Tom Hanks, general articles)
- **Echovita sitemap**: Only 7 Fresno-area obituaries, 13 survivor names (name-only, score 30)

## DB Insert Details
- Table: `people_unified.people` — 4,100 rows inserted
- Pipeline: `oliabo_nashville` — linked via INSERT...SELECT WHERE source='fresno_search'
- Source tag: `source='fresno_search'`
- Lead score: 55
- Status: 'suspect'
- Extra data: `{"taxonomy": "...", "npi": "...", "source_detail": "npi_fresno_crawl"}`

## Taxonomy Bug Fixed
Initial insert stored all occupations as 'Unknown' because `basic.taxonomy_description` returns None in NPI v2.1. Correct field is `taxonomies[0].desc`. Fixed via 8 batch UPDATE statements (CASE WHEN in chunks of 500).

## Pipeline State
| Metric | Value |
|--------|:-----:|
| Pipeline total | 367,737 |
| Fresno leads added | 4,100 |
| Email-verified | 0 |
| Dream Big Fresno date | Aug 15, 2026 (33 days out) |
