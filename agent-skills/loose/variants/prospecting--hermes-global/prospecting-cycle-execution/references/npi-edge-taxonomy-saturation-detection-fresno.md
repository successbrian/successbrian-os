## NPI Edge Taxonomy Saturation Detection — Fresno Metro (Aug 22, 2026)

### Problem
When checking NPI API results against existing database fingerprints, the dedup check method determines whether you correctly identify saturation. Using a NARROW fingerprint set (NPI-specific sources only) produces false negatives — leads that appear "new" but are actually already in the database under non-NPI source tags.

### Verified Finding
- **Broad retest** (50 wellness/therapy taxonomies × 6 cities): 3,216 fetched, 2,588 existing by NPI, 150 existing by name, **0 new**
- **Fingerprint check**: NPI-only sources (20,947) vs ALL sources (103,222) — the 82,275-row gap is filled by `nashville_search`, `atlanta_search`, `fec_donor_*`, etc.
- A taxonomy showing "64 new" against NPI-only fingerprints actually shows **0 new** against ALL-source fingerprints
- The 478 "lost" providers from the broad retest were **not lost** — they were either existing by NPI or filtered by name regex / city whitelist

### Key Rule
Always load fingerprints from the FULL pipeline (`SELECT ... FROM people.people` without source filter), NOT just NPI-prefixed sources.

### Orthopedic Taxonomy Breakthrough (Aug 22, 2026)
After confirming wellness taxonomies were saturated (0 new from 50 taxonomies checked against ALL sources), probing 4 orthopedic/wound-care taxonomies NOT in the original "productive" list yielded 38 genuinely new leads:

| Taxonomy | Fresno | Visalia | Total | Avg Phone |
|----------|--------|---------|-------|-----------|
| orthotist | 22 | 4 | 26 | 559-XXX-XXXX |
| prosthetist | 6 | 3 | 9 | 559-XXX-XXXX |
| pedorthist | 2 | 0 | 2 | 559-XXX-XXXX |
| mastectomy fitter | 0 | 1 | 1 | 559-636-3800 |
| **Total** | **30** | **8** | **38** | All have 559 phones |

All 38 verified as new by checking NPI number AND name+city against the full pipeline fingerprint set.

### Insert Pattern
Pre-verify in Python (load 127,983 existing NPI numbers + 103,232 name+city fingerprints into sets), then use plain `INSERT INTO people.people (...) VALUES (...), (...)` WITHOUT `NOT EXISTS` subquery. The NOT EXISTS on `extra_data->>'npi'` requires a sequential scan of 200M+ rows and times out (>15s per row). Bulk INSERT of 38 rows completes in ~2 seconds.

### Craigslist Fresno Status
`https://fresno.craigslist.org/search/res` — Returns 0 phones, 0 titles, 0 snippets in cron mode. The page requires session cookies or JS rendering. Not a viable automated source.

### YellowPages Status
`https://www.yellowpages.com/fresno-ca/massage-therapists` — Returns Cloudflare challenge page. Curl access blocked by Cloudflare bot protection.

### A2A Hub Verification
The A2A hub at `100.118.196.66:18087` IS reachable from cron mode (reconfirmed Aug 21). `message/send` JSON-RPC returns `{"sent": true, "delivery": "queue"}`. Use dual-path: A2A first, then `agent_reports` INSERT fallback.
