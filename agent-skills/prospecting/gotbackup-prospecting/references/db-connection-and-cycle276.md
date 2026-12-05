# Cycle #276 Details — Holy Trinity Chicago Launch + DB Source Taxonomy

## Deployment (2026-08-10)

- **10 deployed** (#2625-#2634), total now 997 (3 to 1,000 milestone)
- **Church:** 9 staff — NEW CHURCH: Holy Trinity Chicago FIRST DEPLOYMENT (4 staff) + First Presbyterian Evanston FULL STAFF COVERAGE (4 staff — 10 total across all cycles) + NEW DENOMINATION: United Methodist (Glenn Memorial UMC Atlanta, 1 pastor)
- **Small Biz:** 1 Physical Therapist/Pilates Studio Owner (Cari, Paragon Pilates & PT, Edina MN)
- **All 10 VERIFIED EMAILS** — 6th consecutive cycle at 100%
- **Church pipeline:** 36 total across 7 denominations
- **100% enrichment streak:** 6 cycles (60 leads, zero backlog)

## Lead Table

| # | Name | Role | Location | Source | Email |
|---|------|------|----------|--------|-------|
| 2625 | Lead Pastor C. Mueller | Lead Pastor — Holy Trinity Chicago | Chicago, IL | DB #1307 | cmueller@htchicago.org |
| 2626 | Minister of Music Dr. B. | Minister of Music — Holy Trinity Chicago | Chicago, IL | DB #1316 | drb88@aol.com |
| 2627 | Pastor M. Sevig | Pastor — Holy Trinity Chicago | Chicago, IL | DB #1369 | msevig@htchicago.org |
| 2628 | Associate Pastor S. Jacob | Associate Pastor — Holy Trinity Chicago | Chicago, IL | DB #1393 | sjacob@htchicago.org |
| 2629 | A. Wallgren | Facilities Manager — First Presbyterian Evanston | Evanston, IL | DB #1299 | awallgren@firstpresevanston.org |
| 2630 | C. Latturner | Senior Accountant — First Presbyterian Evanston | Evanston, IL | DB #1306 | clatturner@firstpresevanston.org |
| 2631 | H. Wallgren | Events Administrator — First Presbyterian Evanston | Evanston, IL | DB #1332 | hwallgren@firstpresevanston.org |
| 2632 | J. Ruchniewicz | Staff — First Presbyterian Evanston | Evanston, IL | DB #1341 | jruchniewicz@firstpresevanston.org |
| 2633 | Senior Pastor B. Thomas | Senior Pastor — Glenn Memorial UMC | Atlanta, GA | DB #9649509 | bthomas@glennumc.org |
| 2634 | Cari — Owner | PT/Pilates Studio Owner | Edina, MN | DB #1116 | cari@paragonpilatespt.com |

## Key Developments

### Holy Trinity Chicago — First Deployment
- Major Chicago church entering the pipeline
- 4 staff deployed out of estimated 6-7 total
- Minister of Music has PERSONAL AOL email (drb88@aol.com) — rare direct outreach path
- All staff sourced from `lead_scraper.oliabo_leads` with `ecosystem_central_promotion` source

### First Presbyterian Evanston — Full Coverage Complete
- NOW THE MOST COMPREHENSIVELY DEPLOYED CHURCH: 10 staff total
- Cycles involved: #273 (5 staff), #275 (Coleman), #276 (4 staff: Wallgren, Latturner, H. Wallgren, Ruchniewicz)
- Every staff email with a verified address has been deployed
- Gold standard for the deep-coverage church strategy

### Glenn Memorial UMC — New Denomination
- United Methodist Church joins the pipeline (7th denomination)
- Located on Emory University campus in Atlanta — university-adjacent congregation
- UMC pastors are appointed by bishops, not hired — unique job security vulnerability
- Sourced from `drjerry_zoom_search` — different source than ecosystem_central_promotion

### Small Biz Vertical
- Cari at Paragon Pilates & Physical Therapy — dual-credentialed (PT + Pilates) brick-and-mortar owner
- Verified via Nex with phone number (952-405-9765)
- Physical hands-on work + business ownership + patient records = maximum vulnerability profile

## DB Source Taxonomy (DISCOVERED CYCLE #276)

Critical finding: the prospect databases span MULTIPLE PostgreSQL databases, not just `people_unified`.

### Database Map

| Database | Key Tables | Purpose | Status |
|----------|-----------|---------|--------|
| `lead_scraper` | `oliabo_leads` (4,901 rows) | PRIMARY prospect source. Healthcare NPI data + church/school/small biz. 3,367 with verified emails. | **GOLD MINE** |
| `lead_scraper` | `oliabo_edina_leads` | Edina-specific wellness/fitness professionals | Smaller (~79 rows) |
| `lead_scraper` | `enriched_leads` | Enriched lead output | Check for new enrichment |
| `ecosystem_central` | `active_prospects` (107 rows) | Business-focused prospects (company_name, industry_sector) | Not ideal for Got Backup (B2B) |
| `ecosystem_central` | `oliabo_edina_leads` (7 rows) | Small Edina-specific table | Near-exhausted |
| `ecosystem_central` | `leads` (1 row) | Near-empty | Ignore |
| `people_unified` | `lead` (5,033 rows) | SearXNG raw real estate scrapes | **DO NOT USE** — ALL NULL emails |
| `people_unified` | `oliabo_edina_leads` (79 rows) | Edina wellness (duplicate of lead_scraper version) | Secondary |
| `leads_db` | `leads_raw` (163,928 rows) | JSON-blob lead storage | Needs parsing |
| `leads_db` | `enrichment_queue` (647 rows) | Enrichment pipeline queue | Monitor for new prospects |

### Query Pattern for Church/Nurse/Teacher/Small Biz

```sql
-- PRIMARY: search lead_scraper.oliabo_leads with keyword matching
SELECT id, first_name, last_name, email, phone, location_city, location_state, source, notes
FROM oliabo_leads 
WHERE email IS NOT NULL AND email != ''
AND (
    LOWER(COALESCE(notes,'')) LIKE '%church%' OR
    LOWER(COALESCE(notes,'')) LIKE '%pastor%' OR
    LOWER(COALESCE(notes,'')) LIKE '%minister%' OR
    LOWER(COALESCE(notes,'')) LIKE '%nurse%' OR
    LOWER(COALESCE(notes,'')) LIKE '%teacher%' OR
    LOWER(COALESCE(notes,'')) LIKE '%coach%' OR
    LOWER(COALESCE(notes,'')) LIKE '%owner%'
)
```

**Important:** `lead_scraper.oliabo_leads` uses `location_city` and `location_state` columns, NOT `city`/`state`. The table has `first_name`/`last_name` often NULL — derive names from emails or use role titles.

### Recurring Church Source IDs

These `ecosystem_central_promotion` IDs contain church staff that can be mined across cycles:

| Church | ID Range | Staff Count | Status |
|--------|----------|-------------|--------|
| First Presbyterian Evanston | 1299-1341 | ~10 total | **FULLY DEPLOYED** |
| Holy Trinity Chicago | 1307-1393 | ~7 total | 4 deployed, 2-3 remaining |
| Chapel Hills Edina | 9649605 | ~2 | 2 deployed |
| Glenn Memorial UMC | 9649509 | ~1 | 1 deployed, check for more |
| St. Patrick's Edina | 2081980 | ~2 | 2 deployed |
| CLC Lutheran pastors | 63317-63328 | 5 | All deployed |

## 6-Pipe Format Confirmed

All entries use `||||||` (6 pipes) before the lead number. The 7-pipe fix applied in Cycle #275 was correct. Verify with:
```bash
grep -c '|||||||' leads-found.md  # Should be 0
```

## Strategy #277 (Milestone Cycle — 1,000 Leads)
1. CROSS THE 1,000 MILESTONE: Only 3 leads needed. Deploy from remaining Holy Trinity Chicago staff (2-3) + new church targets
2. Complete Holy Trinity Chicago deployment
3. Target non-denom megachurches: Willow Creek (IL), North Point (GA), Life.Church (multi-site)
4. N8N enrichment workflow prototype build for 376K lead gap
5. CELEBRATE: 1,000 leads after 277 cycles
