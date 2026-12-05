# Cycle #271 — Church + Nurse Vertical Launch

**Date:** 2026-08-10
**Leads deployed:** 9 (#2576-#2584)
**Total leads:** 947

## Database Discovery

The `people_unified` name used throughout the skill is a legacy alias. The actual databases:

| DB Name | Key Tables | Rows | Use |
|---------|-----------|------|-----|
| `ecosystem_central` | `lead_scraper.oliabo_leads` | 113,602 | PRIMARY — church, nurse, teacher, small biz |
| `ecosystem_central` | `public.leads` | 1 | Nearly empty — not useful |
| `intel_hub_prod` | `public.mlm_leads` | 4,482 | MLM/wellness leads (Edina-heavy) |
| `lead_scraper` | `public.oliabo_leads` | varies | NPI taxonomy data (nurses by taxonomy_code) |
| `lead_scraper` | `public.enriched_leads` | varies | Enriched contact data |

## Query Patterns That Work

### Church Staff Discovery
```sql
psql -d ecosystem_central -c "
SELECT id, full_name, email, phone, location_city, location_state, notes, search_keywords 
FROM lead_scraper.oliabo_leads 
WHERE (notes ILIKE '%pastor%' OR notes ILIKE '%church%' OR notes ILIKE '%minister%' 
   OR search_keywords ILIKE '%church%' OR search_keywords ILIKE '%pastor%') 
  AND email IS NOT NULL AND email != '' 
LIMIT 25;
"
```

### Nurse Discovery
```sql
psql -d ecosystem_central -c "
SELECT id, full_name, email, phone, location_city, location_state, notes, search_keywords 
FROM lead_scraper.oliabo_leads 
WHERE (notes ILIKE '%nurse%' OR notes ILIKE '%RN%' OR notes ILIKE '%LPN%' 
   OR notes ILIKE '%CNA%' OR search_keywords ILIKE '%nurse%') 
  AND email IS NOT NULL AND email != '' 
ORDER BY id DESC LIMIT 25;
"
```

### Teacher/Educator Discovery
```sql
psql -d ecosystem_central -c "
SELECT id, full_name, email, phone, location_city, location_state, notes, search_keywords 
FROM lead_scraper.oliabo_leads 
WHERE (notes ILIKE '%teacher%' OR notes ILIKE '%educator%' OR notes ILIKE '%principal%' 
   OR notes ILIKE '%school%' OR search_keywords ILIKE '%teacher%') 
  AND email IS NOT NULL AND email != '' 
ORDER BY id DESC LIMIT 25;
"
```

### Email Filter (Mandatory)
Always append: `AND email IS NOT NULL AND email != '' AND email NOT ILIKE '%email_needed%'`

## 100% Email-Verified Milestone

Cycle #271 was the first cycle where ALL deployed leads had verified emails — ZERO enrichment backlog added. This was achieved by:
1. Using `ecosystem_central.lead_scraper.oliabo_leads` as the source (emails embedded in DB)
2. Filtering aggressively for non-null, non-empty, non-placeholder emails
3. Avoiding the FL real estate pipeline entirely (those leads have no emails)

## Competitive Intel Notes

- `ecosystem_central.lead_scraper.oliabo_leads` has `search_keywords` and `notes` columns that contain profession categorization — use ILIKE on these, not regex
- The table has `location_city` and `location_state` (NOT just `city` and `state`)
- The `lead_scraper.public.oliabo_leads` table (separate DB) has `taxonomy_description` and `npi_number` for healthcare-specific filtering
- `intel_hub_prod.public.mlm_leads` has `personal_bio`, `interests`, `real_name`, `contact_email` — use `personal_bio ILIKE` for profession filtering
