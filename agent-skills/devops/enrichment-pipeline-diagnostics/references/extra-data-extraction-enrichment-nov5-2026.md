# Extra Data Extraction Enrichment — Nov 5 2026

## Discovery
During the 2026-11-05 10:05 CDT enrichment heartbeat, a low-cost enrichment vector was identified in the `people.people` table (211M records).

## The Vector
Records with data sitting in `extra_data` jsonb but NOT extracted to primary fields:

| Field | Records with data in extra_data | Primary field IS NULL |
|-------|-------------------------------|----------------------|
| occupation | 23,881 | 23,881 |
| emails (as array) | 4,237 | 4,237 |
| phones (as array) | 4,239 | 4,239 |

## Extraction Logic
```sql
-- Occupation extraction
UPDATE people.people 
SET occupation = extra_data->>'occupation' 
WHERE extra_data ? 'occupation' AND occupation IS NULL AND extra_data->>'occupation' != '';

-- Email extraction (first valid email from array)
UPDATE people.people 
SET primary_email = (extra_data->'emails'->0::int)->>'email' 
WHERE extra_data ? 'emails' AND primary_email IS NULL;

-- Phone extraction (first phone from array)
UPDATE people.people 
SET whatsapp = extra_data->'phones'->0::text 
WHERE extra_data ? 'phones' AND whatsapp IS NULL;
```

## Caveats
- Email array in extra_data may contain multiple emails — need logic to pick the best (not generic, not dead domain)
- Phone array in extra_data is often MSV-shielded numbers (+1XX****YYYY) — may not be usable for outreach
- Occupation in extra_data may be NULL even when key exists — need `!= ''` check
- These records already have extra_data populated from prior scraping (Thatsthem, MSV, Maigret) — no additional scraping cost
- Should update `enrichment_state` to reflect new completeness after extraction

## Priority
Low-cost, no-scrape-needed enrichment. Would immediately improve quality pass rate from 0.08% by ~0.01% (23,881 records out of 211M).

## Related
- Vera enrichment task stall (3,596 pending tasks with no consumer)
- `watch_enrich_feeder` only processes `egpu-*` source records — cannot fill this gap
- Extra data contains NPI registry data (e.g., "Physical Therapist", "Occupational Therapist" in `npi_data.professions`)
