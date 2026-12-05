# People People Table (Directory Contacts)

## Schema (verified 2026-11-27)
- Table: `ecosystem_centl.public.people_people` (in `ecosystem_central` DB)
- **NOT** `people_unified.people` (211M records) — this is the directory contact list
- **NOT** `people_unified.people` (211M records) — this is the directory contact list
- Records: 36 total
- Schema: `person_id` (uuid), `organization_id` (uuid), `first_name`, `last_name`, `handle_or_nickname`, `email`, `phone`, `is_primary_contact` (boolean), `notes` (text), `created_at` (timestamp with tz), `occupation` (text)

### MISSING COLUMNS (critical)
- **NO `id` column** — use `person_id` (uuid)
- **NO `address` column** — no address data exists in this table
- **NO `enrichment_state` column** — enrichment tracking not implemented here
- **NO `updated_at` column**

### Data completeness (2026-11-27)
- Email: 100% complete (0 null of 36)
- Occupation: 100% complete (0 null of 36)
- Phone: 77.8% missing (28 of 36 null), 22.2% complete (8 of 36)
- Address: N/A (column does not exist)

### Related tables
- `public.people_emails` does NOT exist
- `public.people_preferred_queue` — auto-buy config (uuid, organization_id, auto_buy_enabled, max_auto_purchase_usd, categories, last_auto_purchase, total_auto_purchases) — NOT an enrichment queue
- `successbrian_os.email_people_candidates` — 778 records
- `public.people_vendor_enrichment` — 0 records

### Query patterns
```sql
-- Count records
SELECT COUNT(*) FROM public.people_people;

-- Check phone completeness
SELECT COUNT(*) FROM public.people_people WHERE phone IS NULL;
SELECT COUNT(*) FROM public.people_people WHERE phone IS NOT NULL;

-- Get records missing phone
SELECT person_id, first_name, last_name, email, occupation FROM public.people_people WHERE phone IS NULL;

-- Verify schema (always do first)
SELECT column_name, data_type FROM information_schema.columns WHERE table_schema='public' AND table_name='people_people' ORDER BY ordinal_position;
```

### Enrichment notes
- No enrichment_state column means no status tracking — all records are "unprocessed"
- No address column means address enrichment is impossible for this table
- No enrichment scripts available for phone lookup (Ollama empty, V4Pro exhausted)
- 8 records have phone data; 28 do not
