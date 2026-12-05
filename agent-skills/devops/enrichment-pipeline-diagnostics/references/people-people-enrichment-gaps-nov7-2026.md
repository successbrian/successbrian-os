# people_people Enrichment Schema Reality — Nov 7 2026

## people_unified.public.people_people (47 rows)
**Columns**: id, first_name (varchar 100), last_name (varchar 100), full_name (varchar 200), city (varchar 100), state (char 2), created_at
**NO enrichment fields inline**. No email, phone, address, occupation, enrichment_state columns.

## Enrichment stored in SEPARATE tables (FK on person_id)
- **public.people_emails** (53 rows): id, person_id (FK→people_people), email, email_type (personal/work), unique constraint on (person_id, email)
- **public.people_occupations** (64 rows): id, person_id (FK→people_people, UNIQUE), occupation (text), inferred (boolean), created_at
- **47/47 people have emails** — all 47 persons have at least one entry in people_emails
- **47/47 people have occupations** — all 47 persons have at least one entry in people_occupations

## MISSING TABLES — enrichment pipeline cannot proceed
- **NO people_phones table** — phone enrichment target does not exist
- **NO people_addresses table** — address canonicalization target does not exist
- This is NOT a bug — the tables were never created. Enrichment for phone/address requires creating these tables first.

## msv_queue location and access
- Lives in **people_unified.public.msv_queue** (NOT ecosystem_central)
- Owned by **gamma_fleet** — `psql -U successbrian` gets "permission denied"
- Columns: id, person_id (FK), first_name, last_name, city, state, priority (smallint), status (pending/claimed/completed/failed), created_at, claimed_at, completed_at
- Query from `ecosystem_central` will return "relation does not exist"

## v4pro balance — Nov 7 2026
- `ecosystem_central.successbrian_os.v4pro_balance_history`: available=false, usd=-0.01
- Cloud DeepSeek V4 Pro unavailable — local/free models only for enrichment reasoning

## Quality status
- Email completeness: 100% (47/47)
- Occupation completeness: 100% (47/47)
- Phone completeness: 0% (0/47 — no table exists)
- Address completeness: 0% (0/47 — no table exists)
- Overall quality pass rate: 0% (address+phone both required, both missing)
