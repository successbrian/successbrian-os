# People Heartbeat Schema - Oct 31 2026

## People People Table
- **Real table**: `public.people_people` in ecosystem_central
- **Columns**: person_id (uuid), organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation
- **NO address column** in schema — address enrichment is not supported
- Total records: 36, Complete (email+phone+occupation): 8 (22.2%), Missing phone: 28

## External Sources — MISSING
- `public.people_emails` (Holehe results): **DOES NOT EXIST** — primary phone lookup source unavailable
- `public.msv_results` (MSV scraper results): **DOES NOT EXIST** — secondary phone lookup source unavailable
- Both missing = 0% enrichment yield for phone field
- Thatsthem: placeholder only, returns None

## Heartbeat Script
- Script: `/home/agents/workspace/scripts/enrichment-people-heartbeat.py`
- Priority: 1) records with email but no phone, 2) records with no email
- Uses Ollama (qwen2.5:7b) for occupation suggestions when V4Pro unavailable
- Quality gate: 80% completeness threshold, fails at 0% with missing sources

## Knowledge Bridge Column
- Column name: `target_agent` (NOT `target`)
- Schema: id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by
