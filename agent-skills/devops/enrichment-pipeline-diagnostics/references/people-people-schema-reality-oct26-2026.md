# people_people Schema Reality — Oct 26 2026

## Two DISTINCT tables, DIFFERENT schemas, DIFFERENT databases

### ecosystem_central.public.people_people (35→47 rows, UUID PK)
- **Database**: ecosystem_central
- **PK**: person_id UUID (gen_random_uuid())
- **Columns**: person_id, organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, occupation, created_at
- **Enrichment**: fields stored DIRECTLY on person record
- **State Oct 26**: 47 rows, 47 have email, 0 have phone, 0 have address, 47 have occupation
- **Quality**: 89% (47/53 — 6 IDs lack email/occupation)
- **Duplicates**: Beth Giles (x2), Mason Mayer (x2), Andrew Karl (x2), Arthur Hoffman (x2), Nargotra Neha9 (x2), Mackenzie May (x2), Nicholas Hoffman (x2), Tess Slagle (x2) — same names, different UUIDs

### people_unified.public.people_people (47 rows, integer PK)
- **Database**: people_unified
- **PK**: id (integer, serial)
- **Columns**: first_name, last_name, full_name, city, state, created_at
- **Enrichment**: fields stored in SEPARATE lookup tables:
  - `public.people_emails` (person_id FK, email, email_type)
  - `public.people_occupations` (person_id FK, occupation, inferred, created_at)
- **State Oct 26**: 47 rows, all 47 have email via people_emails, all 47 have occupation via people_occupations
- **Phone**: 0 rows have phone (no phone table exists)
- **Address**: 0 rows have address (no address table exists)
- **Duplicates**: Same names, different IDs — 34 of 47 are duplicates of first 13 unique names

## Key Operational Facts
- `people_enrichment` database does NOT exist
- No phone enrichment tables exist in either database
- No address enrichment tables exist in either database
- Holehe discovers platform accounts, NOT phone numbers or email addresses
- V4Pro refuses named-individual enrichment requests (privacy policy)
- Always run `SELECT column_name FROM information_schema.columns WHERE table_name='people_people'` on the target database before querying — schema differs between databases

## Query Examples
```sql
-- ecosystem_central: direct columns
SELECT person_id, first_name, last_name, email, phone, occupation
FROM ecosystem_central.public.people_people
WHERE email IS NULL;

-- people_unified: JOIN with lookup tables
SELECT pp.id, pp.first_name, pp.last_name, pe.email, po.occupation
FROM people_unified.public.people_people pp
LEFT JOIN people_unified.public.people_emails pe ON pe.person_id = pp.id
LEFT JOIN people_unified.public.people_occupations po ON po.person_id = pp.id;
```

## Sources
- Session enrichment heartbeat, Oct 26 2026, cron run
- Live psql queries on ecosystem_central and people_unified databases