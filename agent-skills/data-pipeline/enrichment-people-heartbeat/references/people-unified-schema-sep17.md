# people_unified.people Schema — Sep 17 2026

## Schema Reality (current session)
`people_unified` is a **database**, not a schema. Connect directly: `psql -h /var/run/postgresql -p 5432 -U successbrian -d people_unified`.

Current `people_people` table columns:
- id, first_name, last_name, full_name, city, state, created_at
- **NO** occupation, phone, address, enrichment_state, extra_data columns

This differs from the K11-ALPHA `people.people` schema referenced in the enrichment-people-heartbeat skill (which has occupation, extra_data jsonb, enrichment_state, primary_email, etc.). Likely a schema migration or database routing difference.

## People Emails
Table `people_emails` has: id, person_id, email, email_type
- Foreign key: person_id → people_people.id
- successbrian has SELECT only; memory_writer has read+write (via TCP 127.0.0.1 trust auth)

## Cross-Database Connection (Sep 17 2026)
- Read: `psql -h /var/run/postgresql port=5432 user=successbrian dbname=people_unified` (Unix socket, SELECT only)
- Write: `psql -h 127.0.0.1 port=5432 user=memory_writer dbname=people_unified` (TCP, trust auth, full DML)

## Enrichment DB (same server)
5 tables: enrichment_sessions, holehe_progress, knowledge_base, maigret_progress, metro_priority, work_log
- No msv_queue (different from K11-ALPHA which has public.msv_queue — gamma_fleet only)
- Holehe/Thatsthem are non-viable in cron mode (bot-detected)

## Comparison to K11-ALPHA Schema
| Feature | K11-ALPHA people.people | people_unified.people |
|---------|------------------------|----------------------|
| Occupation column | Yes | NO |
| extra_data (jsonb) | Yes (phone/address) | NO |
| enrichment_state | Yes (CHECK constraint) | NO |
| primary_email | Yes | NO (separate people_emails table) |
| Email table | people.emails | people_emails |
| msv_queue | public.msv_queue (gamma_fleet) | Absent |
| Ollama | 11434 (sometimes unstable) | 11434 (verified healthy Sep 17) |
