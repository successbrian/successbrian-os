# Enrichment-People Heartbeat Procedure

**Purpose:** 30-minute cron heartbeat for people enrichment agent.
**Last run:** Oct 9 2026 08:55 CDT (cron session)

## Step 0: Check DeepSeek V4Pro balance
```sql
SELECT available, usd FROM successbrian_os.v4pro_balance_history 
ORDER BY checked_at DESC LIMIT 1;
```
- If available=true: use DeepSeek for enrichment reasoning
- If available=false or API fails (governor auth / empty content): fall back to Ollama local models
- **Critical:** If API calls fail despite available=true, the balance table may show stale positive. Trust live API result over table. See `references/v4pro-empty-response-pattern-oct9-2026.md`.

## Step 1: Query people needing enrichment

**TWO tables, TWO databases — know which one you're querying:**

### A) `ecosystem_central.public.people_people` (small table, ~36 records)
- Columns: `person_id` (UUID), `first_name`, `last_name`, `handle_or_nickname`, `email`, `phone`, `occupation`, `is_primary_contact`, `notes`
- NO `address`, NO `last_updated`, NO `updated_at`, NO `organization_id` (nullable FK)
- Query: `psql -h localhost -U successbrian -d ecosystem_central -t -A -c "SELECT COUNT(*) FROM public.people_people WHERE phone IS NULL OR phone = '';"`
- This is the table the heartbeat script actually enriches (20 records with email but no phone)
- **Oct 30 correction:** This is the ACTIVE enrichment target. Not legacy. Not doTERRA-specific.

### B) `people_unified.people.people` (214M+ records, LARGE)
- Columns: `id`, `first_name`, `last_name`, `city`, `state`, `occupation`, `primary_email`, `whatsapp`, `created_date`, `enriched_at`
- NO `phone` (whatsapp only), NO `address`, NO `updated_at`
- Query: `psql -h localhost -U successbrian -d people_unified -t -A -c "SELECT COUNT(*) FROM people.people WHERE enrichment_state = 'none' OR enrichment_state IS NULL;"`
- This is the MASSIVE database with 214M records — enrichment_state tracking, 1.6M unenriched
- **DO NOT** mix these up. Different DBs, different schemas, different purposes.

### Connection strings
- Ecosystem_central: `psql -h localhost -U successbrian -d ecosystem_central`
- People_unified: `psql -h localhost -U successbrian -d people_unified` (SEPARATE database, NOT ecosystem_central.people_unified)

## Step 2: Check enrichment sources
```sql
-- Check msv_queue, holehe, thatsthem, scraper output
SELECT * FROM information_schema.tables 
WHERE table_name LIKE '%queue%' OR table_name LIKE '%scraper%';
```

## Step 3: Enrich via LLM (DeepSeek or Ollama)
Build prompt with person_id, name, email for each target. Use JSON response format for database update.

## Step 4: Record throughput
```sql
INSERT INTO successbrian_os.enrichment_throughput_history 
(records_enriched, emails_added, phones_added, addresses_canonicalized, 
 quality_pass_rate, missing_email, missing_phone, missing_address, 
 missing_occupation, queue_depth, blockers) 
VALUES (<N>, <X>, <Y>, <Z>, <P>, <ME>, <MP>, <MA>, <MO>, <Q>, '<blockers>');
```
> ⚠️ All columns have NOT NULL constraint — use 0 for missing values, not NULL.

## Step 5: Write knowledge_bridge
Send summary to Altair via `public.knowledge_bridge` — schema is `(source_agent, target_agent, message, urgency, created_at)`. **CRITICAL: the column is `target_agent`, NOT `target`** — using `target` causes "column does not exist" error. Do NOT use the `target='altair'` phrasing from SOUL.md; use `target_agent='altair'` as the column value.

## Step 6: Write second_brain entry
Record enrichment state, blockers, and any pattern discoveries.

## Known blockers (Oct 9 2026)
- DeepSeek V4Pro: auth failed (governor) despite balance showing available=true/$5.16
- Ollama qwen3:4b: returned all nulls for phone enrichment (no public data for doTERRA wellness advocates)
- No scraper/MSV queue data available for enrichment
- people.people table too large for WHERE enrichment_state queries

**Tags:** enrichment, people, heartbeat, cron, procedure, pipeline
