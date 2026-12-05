---
title: Atlanta Scout Phone-to-Email Enrichment Gap (Jul 20, 2026)
date: 2026-07-20
finding: The oliabo-atlanta pipeline contains CA leads that are phone-only, requiring enrichment for email outreach.
---

# Atlanta Scout Enrichment Gap

## Problem Identified
The Atlanta scout (`oliabo-atlanta`) operates with NPI-sourced leads that have **phone numbers only, no email addresses**. The NPI Registry API does not return email data.

## Findings (Jul 20, 2026)

### Atlanta Pipeline Status
- Total leads: 100
- CA/Fresno metro leads: 100 (100% contamination)
- Leads with verified emails: **0**
- Phone coverage: All 100 have phones

### NPI Discovery Results
When running NPI discovery for Fresno metro via Atlanta scout:
- 544 providers discovered across 6 cities
- All providers have phones extracted via `telephone_number` field
- **All 544 are phone-only, no emails returned by NPI API**
- Distribution: Fresno(307), Clovis(89), Visalia(64), Hanford(50), Madera(25), Tulare(9)

## Workaround Pattern

### Phone-to-Email Enrichment Required
These leads must go through Meghan's enrichment pipeline:
```sql
-- Mark phone-only leads as pending for enrichment
UPDATE lead_scraper.oliabo_leads 
SET status = 'pending' 
WHERE source LIKE 'npi_atlanta%' 
  AND (email IS NULL OR email = '');
```

### SearXNG Noise Issue (Jul 20, 2026)
SearXNG queries for "Fresno wellness" returned:
- Navigation noise: "Fresno County" (not a person)
- Image filenames stored as emails: `u002Faccount-ro-therapists_color_01_1@2x.png`
- Only 1 legitimate email found: `belinda@langinsurance.com` (insurance, not wellness)

**Filter pattern for garbage leads:**
```sql
DELETE FROM lead_scraper.oliabo_leads 
WHERE source = 'searxng_atlanta_search' 
  AND (email NOT LIKE '%@%' OR email LIKE '%@2x.png');
```

## Recommendation
1. Prioritize NPI leads for phone-based outreach
2. Feed phone-only leads to enrichment pipeline immediately
3. Avoid SearXNG for CA wellness discovery (high noise, low yield)