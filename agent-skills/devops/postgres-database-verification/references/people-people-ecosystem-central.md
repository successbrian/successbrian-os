# public.people_people in ecosystem_central

**Discovered: 2026-11-22**

## Location
- **Database**: `ecosystem_central` (connected via `psql -h localhost -U successbrian -d ecosystem_central`)
- **Table**: `public.people_people` (NOT `people_unified.people.people` which is 211M rows)
- **Row count**: 36 records (as of Nov 22)

## Schema (11 columns)
- `person_id` (uuid) — primary key
- `organization_id` (uuid)
- `first_name` (varchar)
- `last_name` (varchar)
- `handle_or_nickname` (varchar)
- `email` (varchar) — 100% complete (0 missing)
- `phone` (varchar) — 77.8% missing (28/36)
- `is_primary_contact` (boolean)
- `notes` (text)
- `created_at` (timestamptz)
- `occupation` (text) — 100% complete (0 missing)

**IMPORTANT**: No `address` column exists. Do NOT query for `address`.

## Enrichment Status
- 100% email complete
- 0% occupation missing (100% complete)
- 77.8% phone missing (28/36)
- No address column in schema
- No `enrichment_state` column (previously assumed)
- Quality pass rate: 22.2% (8/36 have phones)

## Blockers (2026-11-22)
- V4 Pro balance negative (-$0.01), cannot use for phone enrichment
- No `msv_queue` table exists in ecosystem_central
- No Holehe or Thatsthem result tables exist
- Phone enrichment pipeline unavailable

## Related Tables
- `business_core.people` — exists but different schema
- `lead_scraper.people_discovery` — exists but different schema
- `public.people_negotiations` — exists, different purpose
- `public.people_organizations` — exists, different purpose
- `public.people_outreach_logs` — exists, different purpose
- `public.people_preferred_queue` — exists, different purpose
- `public.people_vendor_competitors` — exists, different purpose
- `public.people_vendor_enrichment` — exists, different purpose
- `public.people_vendor_profiles` — exists, different purpose
- `successbrian_os.email_people_candidates` — exists, different purpose
