# Enrichment-People Heartbeat — Sep 17 13:21 CDT

## Run Summary
- **Records processed**: 50 (Edina MN oliabo_leads, IDs 290635978–290636050)
- **Occupation enrichment**: 50/50 via Ollama qwen2.5:7b (all Real Estate Agent)
- **Emails added**: 0 (primary_email NULL on all 50; no rows in people.emails)
- **Phones added**: 0 (no rows in people.phones for any of the 50)
- **Addresses added**: 0 (no rows in people.addresses for any of the 50)
- **Quality gate**: FAILED (0% contact completeness < 80% threshold)
- **All 50 flagged for secondary enrichment**

## Blockers Encountered
1. msv_queue permission denied (gamma_fleet owns table, successbrian has no access)
2. Holehe API returns HTML (bot-detected) in cron mode
3. Thatsthem no Edina data
4. DeepSeek NEGATIVE — free models only

## DB Connection Notes
- Use `psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified` (NOT Unix socket /var/run/postgresql:6432, which fails)
- Target table: `people.people` (schema: people, NOT public)
- Key columns: `primary_email` (NOT email), `occupation`, `enrichment_state`, `created_date` (NOT updated_at)
- Related tables: `people.phones`, `people.addresses`, `people.emails` (linked by person_id)

## Ollama Call Pattern Used
- Model: qwen2.5:7b at http://127.0.0.1:11434/api/generate
- Prompt: name + "based in Edina, Minnesota" → occupation only
- Timeout: 90s, stream=False, temperature=0.1
- 2s delay between calls, 50 calls total, all succeeded
- Result consistency: 50/50 Real Estate Agent (matches Edina directory lead pattern from prior heartbeats)
