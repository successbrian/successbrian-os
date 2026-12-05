# Lumping forensics — 2026-09 session findings

Snapshot (numbers change as the re-link proceeds; technique is durable).

## Confirmed damage
- `people.people` ≈ 210M rows (reltuples estimate).
- `people.addresses` ≈ 1.12M rows covering only 38,827 distinct person_ids.
- Distinct (name+city+state) entities in addresses ≈ 824K → ~21x lump.
- Bucket distribution: 1,617 people w/ 1 addr (clean); 8,070 w/ 51-100; 1,594 w/ 100+.
- ~86% of address-bearing people span 3+ cities; ~86% span 2+ states.

## Culprit chain
1. Old MSV scraper version stored name-keyed JSON arrays (`msv_addresses`, `msv_relatives`)
   and set `source='msv-relative:<parent>'` (relic; current code uses `source='msv_scraper'`).
2. `/home/agents/workspace/migrate_all.py` (~line 223):
   `INSERT INTO people.addresses (person_id, address, source) VALUES (..., 'msv')`
   matched old records to new people by NAME ONLY (`normalize_name` → `matched_person_id`),
   then exploded the whole `msv_addresses` array onto one person_id.
3. Also lumped: `fec_donor` (125 addr/person), `frazer_cms_funeral` (136), `tracey_biller` hot list (74).

## Where addresses come from (source families, % of rows)
- msv-family (`source LIKE 'msv%'`): ~80% of address rows, ~77 addr/person.
- fec: ~92K rows; tracey_biller: ~74K; frazer_funeral: ~18K.

## people.addresses schema
`id, person_id, street, city, state, zip, country, address_type, created_at`
(no `source` column — migrate_all.py's INSERT referenced `address`+`source` columns that no longer exist, so it targeted an older schema).

## people.tasks columns (for re-fetch task creation)
`id, person_id (NOT NULL), task_type (NOT NULL), event_date, due_date, status (default 'pending'),
priority (default 5), assigned_to, notes, created_at, completed_at, source_group,
prompt_data (jsonb), result_data (jsonb), model_name, processing_time, worker_id`.
No general unique constraint — multiple tasks per (person_id, task_type) are allowed.

## FEC deep re-enrichment (created tasks)
- ~80K distinct FEC donors (name+city+state) collapsed into ~1,306 people.
- Created 80,239 tasks: `task_type='fec_deep_enrich'`, `source_group='fec_reclaim'`,
  `prompt_data` carries first_name/last_name/city/state/zip + recover list (employer,
  occupation, amount, date, committee). No worker processes this type yet.
- openFEC API (`api.open.fec.gov`) is public; query by name+city+state.

## State distribution of people.people (~210M)
CA 32.8M dominant; NY 13.9M, TX 13.8M, FL 12.6M, null-state 8.1M, IL/PA 7.2M, WA 6.9M...
Roughly population-proportional; ~3M tagged 'UK' (scraper over-reach); 8.1M null-state (can't geo-enrich).

## Property/wealth enrichment (owner-occupancy signal)
County assessor records give: owner name, beds/baths/sqft/year, and the owner's MAILING address.
`mailing == site address` → owner-occupied (homeowner lives there); different → rental/absentee.
This is a wealth signal for life-insurance/annuity qualification. No property tables exist yet.
Start with CA counties (Fresno/Central Valley), then TX/FL/NY. Zillow/Redfin have ToS+rate-limit
problems — build on assessor sites (free, public) or Regrid/ATTOM for national parcel data.
