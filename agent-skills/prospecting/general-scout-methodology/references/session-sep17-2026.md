# General Scout Session: Sep 17, 2026 — Detailed Findings

## Scripts Used

### Podcast RSS (Professional Niche Rotation)
- **Path**: `/tmp/general_scout_podcast_professional.py`
- **Terms**: 40 professional/trade niches (contractors, trades, personal services, professional services)
- **Source tag**: `general-scout:podcast-rss-fresh-professional`
- **Connection**: psycopg2 → 100.118.53.47:5432, ecosystem_central, successbrian
- **Key functions**: itunes_search(), fetch_feed(), extract_lead(), _is_business_name(), _is_person_name(), _valid_email(), insert_lead_batch()

### Licensing Board (TX CATECH)
- **Path**: `/tmp/general_scout_licensing_tx_catech.py` (initial, no email filter)
- **Path**: `/tmp/general_scout_licensing_personal.py` (with personal-email domain filter)
- **Datasets**: 9 TX education-service-center datasets on data.texas.gov
- **Field pattern**: ceadministratorfirstname + ceadministratorlastname + ceadministratoremail
- **Result**: 0 new leads (all 17,656 personal-email records already in DB)

## Dataset Field Specs

### TX CATECH Education Service Centers
| Dataset ID | Rows | Name Fields | Email Field | Status |
|-----------|------|-------------|-------------|--------|
| pgyj-5euh | 5,273 | ceadministratorfirstname, ceadministratorlastname | ceadministratoremail | Depleted |
| shjz-5r49 | 10,309 | ceadministratorfirstname, ceadministratorlastname | ceadministratoremail | Depleted |
| mjnz-xwcy | 10,192 | ceadministratorfirstname, ceadministratorlastname | ceadministratoremail | Depleted |
| n8ax-73d4 | 3,106 | ceadministratorfirstname, ceadministratorlastname | ceadministratoremail | Depleted |
| 57ze-riwq | 5,775 | ceadministratorfirstname, ceadministratorlastname | ceadministratoremail | Depleted |
| fiuw-37jg | 9,789 | ceadministratorfirstname, ceadministratorlastname | ceadministratoremail | Depleted |
| gxdu-rsbb | 9,615 | ceadministratorfirstname, ceadministratorlastname | ceadministratoremail | Depleted |
| wfet-4eiw | 9,548 | ceadministratorfirstname, ceadministratorlastname | ceadministratoremail | Depleted |
| xgca-u3qh | 466 | first_name, last_name | email | Partially depleted |

## Trigger Keyword Gap
The DB trigger `trg_guard_oliabo_leads_insert` keyword regex does NOT include:
- PRACTICE (caught "Power Practice")
- AGENTS standalone (caught "Smart Agents"; AGENCY is present but AGENTS differs)
- CONSULTING (only in email local-part, not checked by trigger)

## Socrata API Status (Sep 2026)
- Catalog API: DEAD (returns 0 for all queries)
- Direct dataset API: Works for known IDs on data.texas.gov
- Portal DNS failures: fl.gov, az.gov, georgia.gov, ncgov.gov, wi.gov, ky.gov, nv.gov, tn.gov
- Portal 404s: ohio.gov, va.gov, michigan.gov (for non-existent dataset IDs)
- Count format: [{"count": "5273"}] (list, string) — handle with int conversion
