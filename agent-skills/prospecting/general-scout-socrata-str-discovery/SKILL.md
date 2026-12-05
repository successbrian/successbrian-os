---
name: general-scout-socrata-str-discovery
description: Find STR/licensing datasets on Socrata for general-scout.
category: prospecting
trigger: Use when searching for new city/county open-data datasets with person names + emails for general-scout lead generation.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# General Scout: Socrata STR/Licensing Discovery Protocol

## Search Strategy

### 1. Socrata Catalog API (primary)
```
https://data.socrata.com/api/catalog/v1?q=<encoded_query>&limit=20&search_context=datasets
```
Query terms (in priority order):
- `short+term+rental+license+owner+email` → STR permits
- `short+term+rental+permit+applicant+email` → STR applications  
- `vacation+rental+license+owner+email` → vacation rentals
- `transient+occupancy+tax+permit` → tourism permits
- `lodging+business+license+owner+email` → lodging licenses
- `notary+commission+license+email` → notary directories
- `real+estate+salesperson+license+first+name+last+name` → real estate boards
- `professional+license+first+name+last+name` → professional boards
- `contractor+license+first+name+last+name` → contractor boards

### 2. Column Filtering (critical — avoids false positives)
For each catalog result, check `columns_field_name` for:
- **Email field**: any field containing `email` (lowercase)
- **Person name field**: must contain one of: `first_name`, `last_name`, `givenname`, `surname`, `owner_name`, `holder_name`, `applicant_name`, `contact_name`, `license_holder_name`
- **REJECT**: fields like `trade_name`, `business_name`, `vendor_name`, `company_name`, `organization_name` (business entities)

### 3. Direct Dataset Validation
For each promising dataset:
1. Get row count: `https://<domain>/resource/<id>.json?$select=count(*)`
2. Sample 3 rows with `$select=name_field,email_field&$limit=3`
3. Verify names look like PERSONS (e.g., "BRANDI CANNELL", "ASDRUBAL CASTILLO")
4. Verify emails are PERSONAL domains (gmail.com, yahoo.com, etc.) — NOT .gov/.mil
5. Check against existing source_urls in DB to avoid re-ingestion

### 4. Cross-Check Against DB
```sql
SELECT DISTINCT source_url FROM lead_scraper.oliabo_leads WHERE source LIKE 'general-scout%'
```
Skip any dataset whose URL is already in this list.

### 5. City Portal Direct Checks
If Socrata catalog search is exhausted, try direct queries on known STR-heavy city portals:
`data.sandiegocounty.gov`, `data.lacounty.gov`, `data.mass.gov`, `data.ca.gov`, `data.fl.gov`, `data.co.gov`
Use the same dataset IDs found on other portals as starting points.

## Guard Patterns Implemented
- Business-name poison guard: `BUSINESS_NAME_RE` regex matching LLC|INC|CORP|CORPORATION|LTD|LLP|COMPANY|CO\b|P.C.|PLLC|PARTNERSHIP|GROUP|HOLDINGS|ENTERPRISES|ASSOCIATES|SERVICES|SOLUTIONS|CONSULTING|CONSTRUCTION|PROPERTIES|REALTY|MANAGEMENT|AGENCY|VENTURES|CHURCH|MINISTRY|EDUCATION|FOUNDATION|UNIVERSITY|COLLEGE|SCHOOL|INSTITUTE|SEMINARY|STOREFRONTS?|NETWORK|MEDIA|RADIO|CHANNEL|&`
- Role-based email filter: skip info@, admin@, support@, contact@, sales@, noreply@, etc.
- Government domain filter: reject `.gov`, `.mil`, `.state.`, `.county.`, `.cityof.`, `*.us` domains
- Dual-condition SQL dedup: `NOT EXISTS (email)` AND `NOT EXISTS (full_name, email)` pair
- DB trigger `guard_oliabo_leads_insert()` as final authority
- Normalize source names before insertion: the trigger rejects camelCase (`[a-z][A-Z]`) and all-caps names. Convert all-caps to title case and lowercase internal capitals (for example, `McClain` -> `Mcclain`) while preserving the person-name meaning.

## Scripts Created
- `general_scout_str_orlando_dch_0830.py` — ingests Orlando STR (525 rows) + 11 TX CACFP DCH datasets

## References
- `references/socrata-portal-discovery.md` — CRITICAL: global Socrata catalog API returns no domain field; use portal-specific search instead
- `references/socrata-api-change-sep2026.md` — catalog API `search_context` parameter removed Sep 2026