# Atlanta NPI Registry Crawl — July 11, 2026

## Summary
38 Atlanta metro cities × 15 taxonomy categories = **570 API calls** → **23,488 new providers** inserted into `people_unified.people` with `source='npi_atlanta'`, `state='GA'`, `lead_score=40`, `tags=['geo:atlanta_25mi']`. A2A hub heartbeat confirmed at `100.118.196.66:18087`.

## Cities Crawled
atlanta, roswell, alpharetta, marietta, decatur, sandy springs, dunwoody, johns creek, smyrna, buckhead, duluth, lawrenceville, kennesaw, norcross, tucker, lilburn, snellville, stone mountain, college park, east point, mableton, austell, douglasville, fayetteville, peachtree city, newnan, canton, woodstock, acworth, cartersville, gainesville, cumming, suwanee, buford, conyers, stockbridge, mcdonough, griffin

## Top City Yields
| City | New Providers |
|------|:-----------:|
| Atlanta | 2,019 |
| Marietta | 1,495 |
| Decatur | 1,405 |
| Alpharetta | 1,241 |
| Lawrenceville | 1,151 |
| Roswell | 1,104 |
| Cumming | 837 |
| Duluth | 832 |
| Gainesville | 792 |
| Kennesaw | 785 |

## Top Taxonomy Yields
| Category | Count |
|----------|:-----:|
| Nurse Practitioner | 4,501 |
| Pharmacist | 3,473 |
| Physical Therapist | 3,182 |
| Physician | 2,599 |
| Social Worker | 2,393 |
| Chiropractor | 1,823 |
| Occupational Therapist | 1,590 |
| Psychologist | 1,010 |
| Dietitian | 763 |
| Optometrist | 749 |

## Query Pattern — 200M+ Row Table
- **DO NOT USE:** `source LIKE 'npi_atlanta%'` — triggers full table scan, times out
- **USE:** `source = 'npi_atlanta'` — uses index, returns instantly
- **USE:** `source IN ('npi_atlanta', 'npi_chicago')` — uses index for multi-source
- The `source` column is indexed for exact match; wildcard LIKE patterns cannot use the index

## Church Staff — Atlanta Area
- **All Saints' Episcopal Church (Atlanta)** — Ekklesia360 CMS. 9 staff emails extracted via curl+grep from `/about/contact-us/`. Clean HTML with `mailto:` links. Names found in page text near email links.
- **The Square Church (Smyrna)** — Squarespace. 18 staff emails extracted via curl+grep on raw HTML. Emails in `href="mailto:..."` and also as visible text `Name@thesquare.org`. Staff names found in HTML paragraphs adjacent to role titles.
- **Perimeter Church** — Blocked (HTTP 403) via curl.
- **St. John UMC** — Only role-based emails (office@, childrensministry@, etc.). Not useful.

## A2A Hub
- Endpoint: `http://100.118.196.66:18087`
- Heartbeat confirmed working (Returned `{'status': 'active', 'time': ..., 'pending_messages': 0}`)
- Register: `{"jsonrpc":"2.0","method":"agents/register","params":{"agentId":"oliabo-atlanta","displayName":"Oliabo Atlanta Lead Scout","capabilities":["npi_crawl","church_directory","pipeline_seeding"]},"id":<ts>}`
- Heartbeat: `{"jsonrpc":"2.0","method":"agents/heartbeat","params":{"agentId":"oliabo-atlanta","status":"active","stats":{...}},"id":<ts>}`
