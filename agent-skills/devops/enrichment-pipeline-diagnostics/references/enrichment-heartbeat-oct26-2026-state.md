# Enrichment Heartbeat State — Oct 26 2026 Cron Run

## Live Schema State (Verified by psql \d)

### people_unified.public.people_people (47 rows)
- **PK**: id (integer, serial)
- **Columns**: first_name, last_name, full_name, city, state, created_at
- **Enrichment fields stored in SEPARATE lookup tables**:
  - `public.people_emails` (person_id FK, email, email_type)
  - `public.people_occupations` (person_id FK, occupation, inferred, created_at)
- **State**: 47/47 (100%) have email via people_emails, 47/47 (100%) have occupation via people_occupations
- **Phone**: 0 rows have phone (no phone table exists)
- **Address**: 0 rows have address (no address table exists)
- **Duplicates**: Same names, different IDs — 34 of 47 are duplicates of first 13 unique names

### ecosystem_central.public.people_people (35 rows)
- **PK**: person_id (UUID, gen_random_uuid())
- **Columns**: person_id, organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, occupation, created_at
- **Enrichment**: fields stored DIRECTLY on person record
- **State**: 35 rows, 7 fully complete (email+phone+occupation), 28 missing phone, 5 missing email, 0 missing occupation. **20% quality pass rate**.
- **No phone or address enrichment infrastructure exists**.

### people_unified.people.people (211M+ rows)
- FDW foreign table — COUNT(*) and WHERE queries timeout at 300s
- **Working pattern**: `SELECT enrichment_state, COUNT(*) as cnt FROM people.people GROUP BY enrichment_state ORDER BY cnt DESC` — completes in <2s
- Simple COUNT(*) without WHERE also works

## Enrichment Sources Status
- **MSV scraper**: Dark since Jun 2026. msv_queue table exists in people_unified but `successbrian` user has permission denied. msv_results does not exist.
- **Holehe**: CLI installed at ~/.local/bin/holehe. Returns platform accounts only, ZERO phone numbers. ~16% actionable handle rate. Rate-limited (~10 requests per run). NOT viable for bulk enrichment.
- **V4Pro**: $9.04 available but refuses named-individual enrichment (Oct 15 CDT documented). Active refusal for phone/email discovery.
- **Thatsthem/msolver/maigret/msv-firefox**: Not installed / no working API.
- **Ollama qwen2.5:7b**: Returns null for phone numbers.

## Queue Depth (Oct 26 01:32 CDT)
- **qwen_task_queue** (ecosystem_central.successbrian_os): 12 pending
- **raw_dump_enrichment_queue** (ecosystem_central.public): 64 pending
- **msv_queue**: Table does not exist. Skip this field in heartbeat queue depth checks.

## Heartbeat Write-Back Verified Working Oct 26 CDT
- **second_brain INSERT**: Works with `psql -c` for simple values. For complex text with semicolons, use heredoc: `psql <<'EOF'\nINSERT...\nEOF`
- **knowledge_bridge INSERT**: `ecosystem_central.public.knowledge_bridge` columns: source_agent, target_agent, message, urgency, created_at. INSERT verified working.
- **enrichment_throughput_history INSERT**: `ecosystem_central.successbrian_os.enrichment_throughput_history`. All columns NOT NULL — use 0 for missing values.

## Query Pattern: Always Verify Schema at Session Start
```sql
-- people_unified
psql -h localhost -U successbrian -d people_unified -c "\d public.people_people"
psql -h localhost -U successbrian -d people_unified -c "\d public.people_emails"
psql -h localhost -U successbrian -d people_unified -c "\d public.people_occupations"

-- ecosystem_central
psql -h localhost -U successbrian -d ecosystem_central -c "\d public.people_people"
psql -h localhost -U successbrian -d ecosystem_central -c "\d public.knowledge_bridge"
```

## Sources
- Cron enrichment heartbeat run, Oct 26 2026, 01:32 CDT
- Live psql queries on people_unified and ecosystem_central databases
- psql \d table schemas confirmed for all relevant tables
- Queue depth check: qwen_task_queue, raw_dump_enrichment_queue