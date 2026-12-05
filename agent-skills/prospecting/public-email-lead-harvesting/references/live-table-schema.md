# oliabo_leads — verified live schema + connection (2026-08-24)

## Connection
- TCP: `psql -h 127.0.0.1 -p 5432 -U memory_writer -d ecosystem_central` (pw `memorywriter2026`)
- Socket: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central` (no pw)

## `\d lead_scraper.oliabo_leads`

```
id                | integer           | NOT NULL | nextval('lead_scraper.oliabo_leads_id_seq')
city              | varchar(50)       |          |  (nullable)
full_name         | varchar(255)      |
email             | varchar(255)      |          |  <-- EXISTS (older docs wrongly said "no email column")
phone             | varchar(50)       |
location_city     | varchar(100)      |
location_state    | varchar(50)       |
source            | varchar(255)      |
source_url        | text              |
notes             | text              |
search_keywords   | text              |
status            | varchar(50)       | DEFAULT 'new'
quality_score     | integer           |
metadata          | jsonb             |
created_at        | timestamp         | DEFAULT now()   <-- EXISTS (older docs wrongly said "no created_at")
last_processed_by | text              |
```

- Primary key: `id`.
- `lead_scraper.emails.person_id` FKs to `oliabo_leads(id)` (not a separate people table).
- Disabled trigger `trg_mirror_oliabo` (AFTER INSERT → `mirror_oliabo_to_people()`).

## Columns that NO LONGER exist (removed in a past migration)
`person_uuid` (old FK to `lead_scraper.people(id)`), `whatsapp`, `profile_url`, `discovered_at`,
`enriched_at`, `contacted_at`, `enriched_by`.

> The old "set `person_uuid = NULL` or the insert fails" guidance is OBSOLETE — the column is gone.

## Insert pattern (email has NO unique constraint)

```sql
INSERT INTO lead_scraper.oliabo_leads (full_name, email, source, source_url, notes, created_at)
SELECT 'Full Name', 'email@x.com', 'general-scout:<method>', 'url', 'notes', now()
WHERE NOT EXISTS (SELECT 1 FROM lead_scraper.oliabo_leads WHERE email = 'email@x.com');
```

`ON CONFLICT DO NOTHING` is a no-op here because there is no unique index on `email`.
