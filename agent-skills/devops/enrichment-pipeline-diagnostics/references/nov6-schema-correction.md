# Enrichment Pipeline Schema Correction (Nov 6 2026)

## people_unified.people Table
The primary enrichment table is `people_unified.people` (NOT `people_unified.people_people`).

**Key columns:**
- `primary_email` (text, inline) — NOT in separate table
- `occupation` (text, inline) — NOT in separate table  
- `enrichment_state` (enum: 'none'|'partial'|'full'|'msv_only'|'email_only')
- `enriched_at` (timestamptz)
- `msv_date`, `msv_result`, `msv_enriched_at`, `msv_confidence`
- `maigret_result`, `searxng_result`, `vera_result`
- `last_processed_by`

## Phone Data (Separate Table)
`people_unified.people.phones`: person_id (FK to people.people.id), phone (text, NOT NULL), phone_type (text), source (text), created_at. Has unique constraint on (person_id, phone).

## Address Data (Separate Table)  
`people_unified.people.addresses`: person_id (FK), street/city/state/zip/country (text), address_type (text), created_at. Has unique constraint on (person_id, street, city, state WHERE street AND city NOT NULL).

## Pipeline State (Nov 6 2026)
- 10,200 people in queue (1,999 'none', 10,001 'partial', 0 'full')
- 48 enriched in last 24h, 10 still missing email
- 8,902 partial records missing email
- BLOCKERS: msv_scraper output empty, Holehe/Thatsthem/MSV tables absent, emails/phones/addresses tables empty for directory leads
- Quality gate (≥80% completeness) unachievable without external data sources

## Heartbeat Script Bug
`enrichment-people-heartbeat.py` still targets WRONG DB/table — `public.people_people` in `ecosystem_central` DB. This is a DIFFERENT table with different schema (person_id, org_id, first_name, last_name, email, phone). It has NOTHING to do with `people_unified.people.people`. Script produces no meaningful enrichment. **Fix needed**: rewrite to target `people.people` in `people_unified` DB.

## V4 Pro Phone Refusal
deepseek-v4-pro returns null for phone numbers (PII refusal). Use local models for phone enrichment.

## agent_dreams Schema
`public.agent_dreams` columns: id, agent, category, training_topic, title, content, key_findings, metadata (jsonb), created_at. NO `confidence`, `source`, or `expires_at` columns.