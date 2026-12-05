# Enrichment-People Heartbeat — Session Learnings (2026-09-16)

## Context
Dedicated enrichment-people agent runs a 30-minute heartbeat for the people enrichment pipeline.

## Key Findings

### People Schema Discovery
- Target table: `people.people` (schema `people` in `people_unified` database), NOT `public.people_people`
- Key columns: `primary_email` (NOT `email`), `city`, `state`, `country`, `occupation`, `enrichment_state`, `msv_date`, `msv_result`
- NO `phone` column — phone stored in `extra_data` jsonb (69K/211M records only) or `people.emails` table
- 211M+ total records, ~3,700 new per day (bulk scrape imports)
- `enrichment_state` values: `none` (unenriched) → other states as pipeline progresses
- Address data: separate `people.addresses` table (person_id → street, city, state, zip)

### Free Model Fallback Pattern
When DeepSeek balance is NEGATIVE (hard stop on free API inference):
1. Start Ollama: `systemctl start ollama` (was disabled by default)
2. Available models: qwen2.5:7b (primary), qwen3:8b, openbmb/minicpm5-2b, qwen2.5:1.5b
3. Ollama was using 81% CPU on 1 core — start it ONLY when needed and stop after
4. **NAME → OCCUPATION inference is acceptable** (medium confidence)
5. **EMAIL FABRICATION IS NEVER ACCEPTABLE** — always route through Holehe/MSV
6. Quality gate: email+phone+address <80% complete → flag for secondary enrichment via MSV pipeline

### Resource Constraints (Critical)
- K11 Alpha is taxed — verify system capacity before running Ollama inference
- DeepSeek negative balance confirmed from `altair.knowledge_bridge` messages (not training data)
- MSV queue owned by `gamma_fleet` role — permission denied for `successbrian` and `memory_writer` users
- PgBouncer on port 6432, but many scripts connect directly to 5432 (connection limit bypass)

### MSV Pipeline Status
- 36 MSV scraper workers running (IDs 1-4, 6, 10-12, wildcard 1-2, etc.)
- 3,251 records auto-enriched in 1 hour (active pipeline)
- Holehe: 2 processes running (scantrell372@yahoo.com scan observed)
- Thatsthem: 1 slow scraper running (1 req/min rate limit)
- Maigret: 1 enricher running
- Enrichment monolith: running since Sep 8

### Second Brain Schema Gap
`altair.second_brain` does NOT exist in any database (confirmed 2026-09-16). Fallback chain:
1. `altair.system_health_checks` (check_name, status, details JSONB)
2. `altair.agent_dreams` (from_agent, category, dream_summary)
3. `altair.knowledge_bridge` (agent_name, intel_type, severity, title, summary, full_report)

### Insert Queue
`people.insert_queue` contains stale pending records (Aug 29, 17 days old). Records already have email+occupation — just need status update to 'processed'.

## Enrichment Priority Order
1. MSV scrapers (automated, running 24/7)
2. Holehe (email discovery, rate-limited)
3. Thatsthem (phone → email reverse lookup, 1 req/min)
4. Ollama name→occupation (free fallback, medium confidence only)
5. Never fabricate emails or phone numbers