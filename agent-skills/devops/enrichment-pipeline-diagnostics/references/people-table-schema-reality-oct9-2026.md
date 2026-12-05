# People Table Schema Reality — Oct 9 2026

## Two People Tables — Critical Distinction

**WARNING**: There are TWO tables with similar names in the ecosystem. Always verify which one you're querying.

### `people_unified.people` — THE LIVE ENRICHMENT TARGET
- **Database**: `people_unified`
- **Size**: ~211M rows (Oct 9)
- **Schema**: id, first_name, last_name, city, state, occupation, primary_email, whatsapp, created_date, enriched_at
- **Purpose**: Main people enrichment table
- **Problem**: No partial index on enrichment_state — any WHERE enrichment_state query times out
- **Status**: 1.8M records need work, 143K 'full', 1.6M 'none'

### `public.people_people` — LEGACY TABLE (NOT USED FOR ENRICHMENT)
- **Database**: `ecosystem_central`, schema `public`
- **Size**: 21 rows (Oct 9, all doTERRA Atlanta leads)
- **Schema**: person_id (uuid), organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation
- **Missing fields**: NO city, NO state, NO address columns
- **Purpose**: Small manual/crm table, not the enrichment pipeline
- **Phone status**: 20/21 missing phone numbers (Bonnie Budenbender has empty string)
- **Occupation**: 21/21 have occupations filled
- **Email**: 21/21 have emails

## Heartbeat Script Behavior (Oct 9)
- `enrichment-people-heartbeat.py` queries `people_unified.people` for enrichment
- Cron job running as `successbrian` user in `ecosystem_central` database
- Must use explicit credentials for `people_unified` DB (psql -h localhost fails GSSAPI)
- V4 Pro available=true on Oct 9 — but enrichment queries timeout on 211M rows before LLM can help

## Key Takeaway
**Never query `public.people_people` expecting enrichment pipeline results.** That table is 21 rows of manual doTERRA leads with no city/state/address. The real enrichment work is on `people_unified.people`. When writing enrichment-heartbeat tasks, always target the correct database and table.
