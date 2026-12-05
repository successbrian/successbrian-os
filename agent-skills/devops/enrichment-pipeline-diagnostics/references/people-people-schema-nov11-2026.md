# People_People Schema Reality — 2026-11-11

## Source
Verified 2026-11-11 04:47 CDT via `information_schema.columns` on `ecosystem_central.public.people_people`.

## Schema (exact columns, in order)
| Column | Type | Notes |
|--------|------|-------|
| person_id | uuid | PK, not `id` |
| organization_id | uuid | Nullable |
| first_name | varchar | |
| last_name | varchar | |
| handle_or_nickname | varchar | |
| email | varchar | 100% complete in current dataset |
| phone | varchar | 22.2% complete (8/36 have values) |
| is_primary_contact | boolean | |
| notes | text | Primary enrichment container — not inline fields |
| created_at | timestamp with time zone | |
| occupation | text | 100% complete in current dataset |

## NOT in this table
- `full_name` — does not exist
- `city` — does not exist  
- `state` — does not exist
- `address` — does not exist (any enrichment needs external lookup table)
- `last_processed_at` — does not exist (cannot filter by "last updated")
- `id` — uses `person_id` instead

## Key stats at time of audit
- Total records: 36
- Missing phone: 31/36 (86.1%) — 28 NULL + 3 marked 'NOT FOUND'
- Missing email: 0/36 (100% complete)
- Missing occupation: 0/36 (100% complete)
- Notes richness: 21 records have rich notes (>100 chars), 15 have minimal/empty notes

## Enrichment approach
Since `public.people_people` has no address/phone inline fields, enrichment must:
1. Use the `notes` text column for additional context
2. Consider `people.phones` (FK table) for phone enrichment
3. Create new lookup tables for address if needed

## Related tables
- `people.people` — 211M rows, has `primary_email`, `msv_result`, `msv_date`, `searxng_result`, `extra_data` (jsonb), inline enrichment fields
- `public.people_emails` — 53 rows, separate email enrichment
- `public.people_occupations` — 64 rows, separate occupation enrichment
- `people.addresses` — 3.7M rows, FK on person_id
- `people.phones` — 20.8M rows, FK on person_id (columns: id, person_id, phone, phone_type)

## Schema change history
- Oct 7-29 2026: Schema had `id` (int), `first_name`, `last_name`, `full_name`, `city`, `state`, `created_at`
- Nov 11 2026: Schema changed to `person_id` (uuid), `organization_id` (uuid), `handle_or_nickname`, `is_primary_contact` — old columns dropped
