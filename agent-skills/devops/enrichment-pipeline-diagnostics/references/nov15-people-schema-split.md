# People Schema Split: Ecosystem Central vs People Unified (Nov 15 2026)

## Key Finding — Two Different People Tables

**`people_unified.public.people_people`** is a SPARSE core table:
- Columns: `id` (integer), `first_name`, `last_name`, `handle_or_nickname`, `email`, `phone`, `address`, `occupation`, `created_at`
- Wait — actually NO enrichment fields. The live schema is: `id`, `first_name`, `last_name`, `handle_or_nickname`, `city`, `state`, `created_at`
- 47 records total
- **NOT the enrichment target** — no email/phone/address/occupation columns
- Enrichment child tables in people_unified: `people_emails` (person_id FK, email, email_type), `people_occupations` (person_id, occupation, inferred boolean, created_at)
- 53 emails, 64 occupations (ALL 64 have `inferred=true`)

**`ecosystem_central.public.people_people`** is the ENRICHMENT TARGET:
- Columns: `person_id` (uuid PK), `organization_id` (uuid FK), `first_name`, `last_name`, `handle_or_nickname` (not null), `email`, `phone`, `is_primary_contact` (bool, default true), `notes` (text), `created_at` (timestamptz, not null), `occupation` (text)
- 36 records total
- 0 missing email, 28 missing phone (78%), 0 missing occupation
- 0 records updated in last 24h

**`ecosystem_central.altair.second_brain`** — active second_brain table for ecosystem_central queries. NOT `public.second_brain`.

## knowledge_bridge Schema Varies by DB

- `people_unified.public.knowledge_bridge`: `agent_name`, `intel_type`, `severity`, `title`, `summary`, `full_report`, `source_urls` (text[]), `raw_data` (jsonb), `processed_at`
- NOT `ecosystem_central` schema (different columns)
- **Always `\d knowledge_bridge` before inserting**

## raw_dump_enrichment_queue is NOT People Enrichment

- Location: `ecosystem_central.public.raw_dump_enrichment_queue`
- Contains content ideas (content_idea_id, source_url, enrichment_type, status, extracted_data)
- 64 items — all `fetch_meta` enrichment for content, NOT people
- Irrelevant for people enrichment heartbeat

## Verification Command (Run Every Session)

```sql
-- Check which DB has which people table
\c people_unified
SELECT COUNT(*) FROM public.people_people;
\d public.people_people

\c ecosystem_central
SELECT COUNT(*) FROM public.people_people;
\d public.people_people

-- Check second_brain location
\c ecosystem_central
SELECT schemaname, tablename FROM pg_tables WHERE tablename = 'second_brain';
```
