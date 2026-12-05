# Oliabo Schema Reference (verified 2026-09-17)

All Oliabo tables live in `people_unified` database - NOT in `altair` or `ecosystem_central`.

## oliabo_leads (people_unified)
Key columns for pipeline queries:
- `id` (integer, PK)
- `city` (varchar(50), NOT NULL, default 'edina')
- `full_name` (varchar(255))
- `email` (varchar(255))
- `phone` (varchar(50))
- `location_city` (varchar(100))
- `location_state` (varchar(10))
- `source` (varchar(100))
- `source_url` (text)
- `notes` (text)
- `search_keywords` (text)
- `status` (varchar(50), default 'new') - funnel stage; NOT `stage`
- `quality_score` (integer, default 50)
- `metadata` (jsonb, default '{}')
- `discovered_at` (timestamp with tz, default now()) - age; NOT `updated_at`
- `last_processed_by` (text)
- `msv_data` (jsonb, default '{}') - enrichment data; NOT `enrichment_state`
- `enriched_at` (timestamp)
- `msv_phones`, `msv_relatives`, `msv_addresses`, `msv_error` (text)

Indexes: pkey, idx_oliabo_leads_city, idx_oliabo_leads_email, idx_oliabo_leads_status
**No `stage`, `enrichment_state`, or `updated_at` columns exist.**

### Common filters
- Leads in new stage: `WHERE status = 'new'`
- Leads with email+phone: `WHERE email IS NOT NULL AND email != '' AND phone IS NOT NULL AND phone != ''`
- Age: `WHERE discovered_at < now() - interval '7 days'`

## oliabo_events (people_unified)
- `id` (integer, PK)
- `name` (text, NOT NULL)
- `event_date` (date, NOT NULL) - NOT `event_time`
- `metro` (text, NOT NULL)
- `registrations` (integer, default 0)
- `status` (text, default 'planning')
- `created_at` (timestamp with tz, default now())

**No `event_type`, `lead_id`, or `event_time` columns.** Events track metro events, not pipeline events.

## oliabo_finances (people_unified)
- `id`, `transaction_type`, `category`, `amount`, `description`, `transaction_date`, `created_at`
- Empty as of 2026-09-17 - no revenue data recorded.

## oliabo_edina_leads (people_unified)
Subset for Edina MN leads. Check live schema for columns.

## oliabo_social (people_unified)
Social engagement data. Check live schema for columns.

## oliabo_content (people_unified)
Content pipeline data. Check live schema for columns.

## Query pattern
Always connect to `people_unified` for Oliabo data:
psql -h /var/run/postgresql -U successbrian -d people_unified -c "SELECT ..."