# Database Access Patterns — Verified Aug 10, 2026 (Cycle #262)

## CRITICAL: `people_unified` DOES NOT EXIST

The database `people_unified` referenced in older skill documentation **does not exist** on K11-Alpha. It was fabricated in earlier cycles. The actual databases and their correct access patterns are documented below.

## Actual Database Landscape (Verified Cycle #262)

| Database | Key Tables | Owner | Access | Notes |
|----------|-----------|-------|--------|-------|
| `lead_scraper` | `oliabo_leads` (4,901 rows), `oliabo_edina_leads` (105 rows) | `successbrian` | Bare `psql -d lead_scraper` | Primary Got Backup source. Flat schema with `full_name`, `email`, `address_city`, `address_state`. |
| `contact_management` | `leads` (9,035 rows, JSONB) | `postgres` | `sudo -u postgres psql -d contact_management` | ALL Hawaii data (`state: "HI"`). NOT a FL real estate source. |
| `intel_hub_prod` | `mlm_leads` (4,482 rows) | `alpha_admin` | Requires `sudo -u postgres` or `alpha_admin` role | Reddit handles, mostly unenriched. Low yield for Got Backup. |
| `ecosystem_central` | `leads` (deal leads), `people_people` (21 rows), `contacts` (0 rows) | `postgres`/mixed | `sudo -u postgres psql -d ecosystem_central` | Hardware/deal leads only. Not useful for Got Backup. |
| `enrichment` | `enrichment_sessions`, `holehe_progress`, etc. | `successbrian` | Bare `psql -d enrichment` | Enrichment pipeline tracking only. |
| `altair` | `gemini_quota_state`, `fleet_knowledge`, etc. | `successbrian` | Bare `psql -d altair` | Infrastructure only. No lead data. |

## Key Query Patterns (Verified Cycle #262)

### MN Wellness/MLM Leads (oliabo_edina_leads)
```bash
psql -d lead_scraper -c "SELECT id, full_name, city, state, email, phone, source, event_grade 
FROM oliabo_edina_leads WHERE email IS NOT NULL 
ORDER BY lead_score DESC NULLS LAST, RANDOM() LIMIT 10;"
```
Schema: `id, first_name, last_name, full_name, city, state, phone, email, source, event_status, event_grade, lead_score, source_url, notes, created_at`

### TN/Cross-State MLM Leads (oliabo_leads)
```bash
psql -d lead_scraper -c "SELECT id, full_name, taxonomy_description, address_city, address_state, email, phone, source 
FROM oliabo_leads WHERE email IS NOT NULL AND address_state = 'TN' 
ORDER BY RANDOM() LIMIT 10;"
```
Schema: `id, npi_number, first_name, last_name, full_name, address_line1, address_city, address_state, address_zip, phone, email, taxonomy_description, taxonomy_code, city, source, created_at, location_city, location_state, source_url, notes, status, quality_score, metadata`

### Hawaii Oliabo Leads (contact_management.leads — requires sudo)
```bash
sudo -u postgres psql -d contact_management -c "SELECT id, data->>'name' as name, data->>'email' as email, 
data->>'phone' as phone, data->>'state' as state FROM leads WHERE status = 'new' ORDER BY RANDOM() LIMIT 5;"
```
**ALL 9,035 rows are `state: HI`.** No FL data. JSONB `data` column with keys: `name, email, phone, state, city, saw_demo, whatsapp, interests, attended_event, other_detail`.

### Reddit MLM Leads (intel_hub_prod.mlm_leads — requires sudo)
```bash
sudo -u postgres psql -d intel_hub_prod -c "SELECT id, reddit_handle, real_name, contact_email, interests 
FROM mlm_leads WHERE real_name IS NOT NULL AND contact_email IS NOT NULL ORDER BY engagement_score DESC LIMIT 10;"
```
4,482 rows. Mostly unenriched Reddit handles. Low yield — most `real_name` and `contact_email` are NULL.

## MLM Sourcing Strategy (Updated Cycle #262)

Active/ex-MLM distributors are found in `oliabo_leads` (lead_scraper) via source/email patterns:

```sql
-- Active MLM distributors (by domain in email)
SELECT id, full_name, address_city, address_state, email FROM oliabo_leads 
WHERE email ILIKE '%@doterra%' OR email ILIKE '%@arbonne%' 
   OR email ILIKE '%@itworks%' OR email ILIKE '%@marykay%'
ORDER BY RANDOM() LIMIT 10;

-- Ex-MLM distributors (by source tag)
SELECT id, full_name, address_city, address_state, email FROM oliabo_leads 
WHERE source ILIKE '%ex_%' OR source ILIKE '%sipology%' 
   OR notes ILIKE '%former%' OR notes ILIKE '%ex-%'
ORDER BY RANDOM() LIMIT 10;
```

## FL Real Estate Pipeline — SOURCE BLOCKED (Cycle #262)

The FL real estate agent pipeline (326 cities, 48% penetration) was sourced from web scraping of realtor directories — NOT from any database table. The `contact_management.leads` table (9,035 rows) is 100% Hawaii data. FL lead source needs re-establishment via web scraping infrastructure.
