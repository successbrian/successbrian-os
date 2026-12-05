# Nov 7 2026 — Enrichment Pipeline State & Fixes

## People Table Reality (ecosystem_central.public)

- `public.people_people` (36 rows): id, first_name, last_name, full_name, city, state, created_at. NO email/phone/occupation inline.
- Enrichment stored in separate tables: `public.people_emails` (53 rows), `public.people_occupations` (64 rows).
- `people.addresses` (3.7M rows, FK on person_id).
- **ALWAYS specify full path**: `ecosystem_central.public.people_people` — NOT `people_unified.people` (doesn't exist).

## Records Split
- 18 Aug 2026 synthetic test records (generic Gmails, no real phone data)
- 18 Oct 2026 real rolodex contacts (Brian, Meghan, family, business associates)

## Current State (Nov 7 20:23 CDT)
- 36 total, 36 have email, 36 have occupation, 8 have phone
- 28 records (78%) missing phone
- 8 records complete (22%)

## V4Pro Status
- Balance: -0.01 USD (available=false)
- Cloud model unavailable → fall back to Ollama qwen2.5:7b
- Ollama also cannot do phone lookup → enrichment blocked

## ThatSthem Scraper Bug
- `thatsthem_slow_scraper.py` targets `people_unified` schema (deprecated)
- Real contacts in `ecosystem_central.public.people_people`
- FIX: Update scraper's DB_NAME='ecosystem_central', use memory_writer credentials
- Until fixed: phone enrichment for 10 real rolodex contacts blocked

## enrichment_throughput_history Schema Note
- `missing_address` column is INTEGER, NOT varchar
- INSERT with 'N/A' fails: `invalid input syntax for type integer`
- Always use 0 for address counts unless measured

## Queue State
- qwen_task_queue: 0 pending
- work_queue: 0 pending
- No enrichment pipeline tasks in flight
