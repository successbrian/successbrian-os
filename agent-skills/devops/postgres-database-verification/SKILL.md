---
name: postgres-database-verification
description: Verify live PG schema before trusting SQL; fix bloat.
version: 1.0.0
category: devops
tags: [postgresql, schema, indexes, autovacuum, verification, bloat, psql, hallucination]
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# PostgreSQL Database Verification & Remediation

### Schema Drift Pattern (Nov 25 2026)

When querying tables you're unsure about, NEVER guess column names. The ecosystem has 8+ documented schema drift patterns:

**Critical mismatches to check BEFORE querying:**
| Table | Wrong assumption | Correct column |
|-------|------------------|----------------|
| `v_financial_dashboard` | Exists | Does NOT exist — use `v_sbos_progress_rollup` or `dealsdesk_deals` for revenue |
| `deals` table | `status` column | Use `stage` instead |
| `deal_desk_flips` | `sale_price`, `profit` columns | Use `selling_price`, `profit` (no sale_price) |
| `knowledge_bridge` | `source`, `target` | Use `source_agent`, `target_agent` |
| `agent_dreams` | `source_agent` | Use `agent` |
| `system_operations_log` | `created_at`, `severity` | Use `timestamp`, `status` |
| `altair.second_brain` | `::timestamptz` cast on expiry value | Use bare datetime string — `'2026-12-09 01:56:04'` not `'{val}::timestamptz'` — cast fails with "invalid input syntax" |
| `people.people` (people_unified) | Has `phone` column | No `phone` column — has `whatsapp` instead. Email column is `primary_email`, not `email`. 218M+ rows — aggregates (COUNT/GROUP BY) timeout >300s, use LIMIT-based sampling |
| `people.people` (people_unified) | `enrichment_state = 'none'` | 16 of 77 drjerry records have `enrichment_state = NULL` (empty string in psql output), not `enrichment_state = 'none'`. GROUP BY treats these as separate groups. Use `enrichment_state IS NULL` to catch nulls |
| `pipeline_health` | `last_check`, `pipeline_name` | Check actual schema — columns differ |
| `recheck_registry` | `public.*` in all DBs | Only in `ecosystem_central.public.recheck_registry` if it exists (may be sparse) |
| `people_people` | Has address column | NO address column. Schema: person_id, first_name, last_name, handle_or_nickname, email, phone, occupation. 36 records as of Nov 2026. 28/36 missing phone only. |
| `enrichment_throughput_history` (successbrian_os) | `inserted_at`, `run_timestamp` | Column is `checked_at`. Schema: id, checked_at, records_enriched, emails_added, phones_added, addresses_canonicalized, quality_pass_rate, missing_email, missing_phone, missing_address, missing_occupation, queue_depth, blockers, source |ck_registry` (altair) | `recheck_date` | Use `last_verified_at` |

**When in doubt, run this FIRST:**
```sql
SELECT column_name, data_type FROM information_schema.columns
WHERE table_schema='public' AND table_name='<tablename>'
ORDER BY ordinal_position;
```

**Shell quoting in execute_code:** When running psql from execute_code, shell variable expansion breaks psql commands. Use `subprocess.run(['psql', ...])` with proper env dict instead of f-strings with single quotes inside. See `references/psql-quoting-pitfalls.md`. `ecosystem_central.public` (column is `check_time` NOT `created_at`)
   - `a2a_agents` → `ecosystem_central.altair` (column is `last_seen` NOT `last_heartbeat`)
   - `oliabo_pipelines` → `ecosystem_central.public` (columns: `lead_id`, `notes`, `pipeline_stage` — NOT `name`/`pipeline`)
4. **Pattern:** Step 0 of any SQL write = run `information_schema.tables` search. Step 1 = run `information_schema.columns`. Never trust column names from memory, documentation, or prior sessions.

### CRITICAL — knowledge_bridge multi-schema trap (Nov 7 2026)
Querying `information_schema.columns` for `knowledge_bridge` WITHOUT `table_schema='public'` returns DUPLICATED column names (id, created_at, urgency, read_at appear twice) because KB tables exist in multiple schemas. Always filter: `WHERE table_name='knowledge_bridge' AND table_schema='public' ORDER BY ordinal_position`. Live `public.knowledge_bridge` columns: id, source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by.

### CRITICAL — psql -c quoting fails with complex SQL (Nov 13 2026)
Never use `psql -c "..."` when SQL contains apostrophes, parentheses, or multi-line content. The shell will split arguments and psql will fail with "extra command-line argument ignored" or syntax errors. **Always use temp file pattern:** write SQL to `/tmp/query.sql`, then run `psql -f /tmp/query.sql`. Use `$$ ...

## CRITICAL — second_brain schema drift (Nov 19 2026 — REVERSED)
`second_brain` exists in MULTIPLE databases and schemas. It is NOT guaranteed to be in any single location:
- `altair` DB: exists as BOTH `public.second_brain` AND `altair.second_brain` (richest entries)
- `people_unified` DB: exists as `public.second_brain` (fewer columns, fewer entries)
- `successbrian_os` DB: does NOT exist
- Dream #208 (Sep 16) said "always use `public.*`" — WRONG. The schema varies by database.
**ALWAYS verify first:** `psql -h localhost -U successbrian -d <db> -t -A -c "SELECT schemaname, tablename FROM pg_tables WHERE tablename = 'second_brain';"`
Then use the correct `schema.tablename` path for the database you're connected to. second_brain table. `public.second_brain` does NOT exist — querying it fails with `ERROR: relation "public.second_brain" does not exist`. The `altair` schema contains 100+ tables including second_brain, agent_dreams, knowledge_bridge, issues, recheck_registry, research_insights, gpu_specs, etc. The second-brain skill's instruction to "always use public.*" is WRONG. Always verify with `SELECT table_schema, table_name FROM information_schema.tables WHERE table_name='second_brain' ORDER BY table_schema;` before querying.

## CRITICAL — people_people has two different schemas across databases (Nov 12 2026)
`ecosystem_central.public.people_people`: 36 rows, columns: person_id (uuid), organization_id, first_name, last_name, handle_or_nickname, email, phone, is_primary_contact, notes, created_at, occupation. Has contact fields.
`people_unified.public.people_people`: 47 rows, columns: id, first_name, last_name, full_name, city, state, created_at. NO contact fields (no email, phone, address, occupation).
Same table name, different schema, different database. Always verify which database/schema before querying people data.
**Always query `information_schema.columns` before any INSERT**. The same table name in different databases has DIFFERENT schemas:

| Table | Database | Key columns (first 5) |
|-------|----------|----------------------|
| knowledge_bridge | ecosystem_central | id, source_agent, target_agent, message, urgency |
| knowledge_bridge | altair | id, target, source, message, created_at |
| agent_dreams | ecosystem_central | id, agent, category, training_topic, title |
| agent_dreams | altair | id, agent, category, training_topic, title (same schema, verify anyway) |
| second_brain | ecosystem_central | NO "summary" column — use topic/content |
| second_brain | altair | id, topic, category, content, confidence |

**Pattern that caused 3 failed INSERTs (Nov 8)**: Writing to ecosystem_central.second_brain with "summary" column (doesn't exist), writing to altair.knowledge_bridge with source_agent/target_agent (altair uses source/target), writing to ecosystem_central.agent_dreams with wrong column set. **Fix: always `\d table_name` or query information_schema FIRST before INSERT.**

## CRITICAL — system_operations_log schema (Nov 8 2026)
`system_operations_log` in ecosystem_central uses: id, timestamp, subsystem, action_type, status, payload (jsonb), llm_response, error_message, execution_time_ms. NOT event_type/service/message. Always query schema before INSERT.

**Nov 7 2026 — CRITICAL: people.addresses/phones in `people` schema, NOT `public`**: `people.addresses` (3.7M rows, columns: id, person_id, street, city, state, zip, country, address_type, created_at) and `people.phones` (20.8M rows, columns: id, person_id, phone, phone_type, last_tried, created_at, source) live in `people_unified.people` schema — NOT `public.addresses` or `public.phones`. Querying `public.addresses` or `public.phones` returns "relation does not exist". When verifying people enrichment schema, check `people_unified.people.addresses` and `people_unified.people.phones`, not the public schema. Only 3 of 47 people_people have addresses, 25 of 47 have phones linked via person_id FK.

**Nov 7 2026 — CRITICAL: msv_queue lives in people_unified, NOT ecosystem_central**: `msv_queue` is in `people_unified.public.msv_queue` (owned by `gamma_fleet`). `ecosystem_central.public.msv_queue` does NOT exist. Querying `ecosystem_central` for it returns "relation does not exist". Also: `psql -U successbrian` gets permission denied on `msv_queue` (owned by `gamma_fleet`) — use `gamma_fleet` user or `people_unified` schema context. Enrichment pipeline MUST query `people_unified` for queue depth, not `ecosystem_central`.
`msv_queue` is in `people_unified.public.msv_queue` (owned by `gamma_fleet`). `ecosystem_central.public.msv_queue` does NOT exist. Querying `ecosystem_central` for it returns "relation does not exist". Also: `psql -U successbrian` gets permission denied on `msv_queue` (owned by `gamma_fleet`) — use `gamma_fleet` user or `people_unified` schema context. Enrichment pipeline MUST query `people_unified` for queue depth, not `ecosystem_central`.

## CRITICAL — public.leads uses 'funnel_stage' not 'stage' (Nov 7 2026)
`public.leads` pipeline state lives in `funnel_stage` column, NOT `stage`. Always verify column names before writing SQL — schema may differ from assumptions.

## CRITICAL — people_people schema TRAP (Nov 7 2026)

TWO `people_people` tables with DIFFERENT schemas:
1. `public.people_people` (leads_db): integer PK, 47 rows (Oct 28 was 53 — 6 dropped). Schema: id int, first_name varchar(100), last_name varchar(100), full_name varchar(200), city varchar(100), state char(2), created_at. NO email/phone/occupation columns. Separate: `people_emails` (53 rows), `people_occupations` (64 rows).
2. `people_unified.people_people`: 53 rows, UUID PK, inline email/phone/occupation fields. ecosystem_central.people_people is a third DIFFERENT table (UUID PK, inline fields, 36 rows).

Oct 28 second_brain entry #4971 documented `public.people_people` with enrichment columns (person_id uuid, email, phone, occupation, notes, organization_id) — this is COMPLETELY WRONG. The table was recreated without those columns. ALWAYS run `\d public.people_people` before enrichment writes. If a second_brain entry claims `people_people` has inline enrichment columns, it's stale.

## CRITICAL — people_unified.lead Schema (Nov 6 2026)

**Oliabo leads live in `people_unified.lead` (NOT people_people).** Key columns: `id` (integer PK), `full_name`, `phone`, `email`, `city`, `state`, `pipeline`, `source`, `source_url`, `status`, `score`, `notes`, `created_at`, `updated_at`. 1,420 records — 100% email+phone coverage. Status values: 'new' (most), 'outreach_triggered'.

## CRITICAL — monitoring_system_health Schema (Nov 7 2026)

Column names are NOT intuitive. Live PG columns:
- `id` (integer PK)
- `check_name` (text)
- `status` (text — 'healthy', 'degraded', 'down', etc.)
- `details` (jsonb — NOT text!)
- `checked_at` (timestamptz)

WRONG columns that FAIL: `updated_at`, `service_name`, `message`, `timestamp`.
Use `LEFT(details::text, 60)` not `LEFT(details, 60)` — details is jsonb, left() requires text.

## CRITICAL — revenue_events & revenue_velocity (Nov 7 2026)

**ecosystem_central.revenue_events**: `id`, `source`, `listing_id`, `event_type`, `gross_amount`, `net_amount`, `fees`, `currency`, `occurred_at` (NOT `created_at`, NOT `event_date`), `recorded_at`, `metadata`. SUM(net_amount) for total revenue.

**ecosystem_central.revenue_velocity**: `id`, `period_start`, `period_end`, `source`, `deals_count`, `gross_revenue`, `net_revenue`, `avg_deal_size`, `created_at`. Often has 0 rows — check count before relying on velocity data.

## CRITICAL — monitoring_system_health Schema (Nov 7 2026)

Column names are NOT intuitive. Live PG columns:
- `id` (integer PK)
- `check_name` (text)
- `status` (text — 'healthy', 'degraded', 'down', etc.)
- `details` (jsonb — NOT text!)
- `checked_at` (timestamptz)

WRONG columns that FAIL: `updated_at`, `service_name`, `message`, `timestamp`.
Use `LEFT(details::text, 60)` not `LEFT(details, 60)` — details is jsonb, left() requires text.

## CRITICAL — public.knowledge_bridge INSERT Columns (Nov 6 2026)

**Working INSERT columns**: `source_agent`, `target_agent`, `message`, `urgency`, `created_at` (auto). 
**DO NOT use**: `subject` (column does not exist in INSERT path), `sender` (column does not exist in INSERT path).
**SELECT columns differ from INSERT columns** — schema shows both altair.* and public.* variants with different column sets. Always test INSERT with minimal columns first.
**target** column (text type) can be used for routing (e.g., 'oliabo-lead', 'altair', 'all').

## CRITICAL — people_unified.people Schema (Nov 6 2026)

**The primary enrichment table is `people_unified.people`, NOT `people_unified.people_people`.** This is a large table (10,000+ records) used by the enrichment pipeline. Key columns: `primary_email` (text, inline), `occupation` (text, inline), `enrichment_state` (enum: 'none'|'partial'|'full'|'msv_only'|'email_only'), `enriched_at` (timestamptz), `msv_date`, `msv_result`, `msv_enriched_at`, `msv_confidence`, `maigret_result`, `searxng_result`, `vera_result`, `last_processed_by`. **Phone data is in `people.phones` (separate table: person_id FK, phone text, phone_type, source)**. **Address data is in `people.addresses` (separate table: person_id FK, street/city/state/zip/country)**. This table is DIFFERENT from `people_unified.people_people` — do not confuse them. Always `\\d people.people` in `people_unified` before querying enrichment data.

## CRITICAL — calendar_goal_fk → brian_goals.id (Nov 16 2026)

`calendar_events.linked_goal_id` has FK constraint `calendar_goal_fk → brian_goals.id`. It does NOT point to `public.goals.id`. When inserting calendar_events for initiative goals (e.g., Initiative 16 N8N Automations goals in `public.goals`), you MUST use `linked_initiative_id` and `linked_entity_id` instead of `linked_goal_id`, OR ensure the goal exists in `brian_goals` first. Using `linked_goal_id` with a `public.goals` ID will fail with "foreign key violation".

## CRITICAL — calendar_events.event_type check constraint (Nov 16 2026)

`calendar_events.event_type` is a CHECK constraint with only 7 allowed values: 'meeting', 'block', 'reminder', 'milestone', 'deadline', 'focus_time', 'personal'. Attempting to insert 'n8n_workflow' or any other value will fail. Use 'block' for workflow scheduling entries.

## CRITICAL — altair.second_brain.expires_at NOT NULL (Nov 16 2026)

`altair.second_brain` table has a NOT NULL constraint on `expires_at`. Every INSERT must include this column — omitting it causes "null value in column expires_at violates not-null constraint". Use `NOW() + INTERVAL '30 days'` or a fixed timestamp like `'2026-12-16'::timestamp`. This differs from some other second_brain variants that allow NULL.

## Cursor Factory (psycopg2 RealDictCursor)

When a Python module uses `c.cursor()` but calls `fetchone()["column_name"]`, it expects dict-like access. Plain cursors return tuples — `row["id"]` raises `TypeError: tuple indices must be integers`. The fix: either use `c.cursor(cursor_factory=RealDictCursor)` or `from psycopg2.extras import RealDictCursor; c = _conn().cursor(cursor_factory=RealDictCursor)`. **Always check this when a module compiles clean but fails at runtime.**

## Dead Parameter Bug Pattern (2026-11-05)

When surveying a Python-PostgreSQL client module, verify that every documented function parameter is actually applied in SQL. A parameter accepted in the signature but absent from the WHERE clause is a silent bug — the caller thinks they filtered but the DB returned everything. In `second_brain.py`, `query()` and `search()` both accepted `min_confidence` but never applied it to SQL, causing agents to receive facts below their trust threshold. Fix: build an `IN ('high','medium')` clause from the confidence ordering dict, exclude 'expired', and add before ORDER BY.

## People People Schema (Nov 4 2026 — VERIFIED — CRITICAL UPDATE)

**TWO SEPARATE people_people TABLES — DO NOT CONFUSE:**

**A) ecosystem_central.public.people_people** — Directory leads (small, ~47 records)
| Column | Type | PK | Notes |
|--------|------|----|-------|
| id | integer | YES | SERIAL PK (NOT UUID) |
| first_name | varchar(100) | | |
| last_name | varchar(100) | | |
| full_name | varchar(200) | | |
| city | varchar(100) | | |
| state | char(2) | | |
| created_at | timestamp | | default now() |

**Related tables in ecosystem_central:**
- `public.people_emails` (person_id FK → people_people.id, email varchar, email_type)
- `public.people_occupations` (person_id FK → people_people.id, occupation text, inferred bool, UNIQUE(person_id))
- **Nov 5 2026 — DB permission boundary**: `successbrian` user has READ on `people_emails` but CANNOT UPDATE/DELETE (permission denied). `people_occupations` allows DELETE but not UPDATE. Email dedup requires superuser/role escalation.
- **Nov 5 2026 — people_occupations schema**: `id` (integer PK), `person_id` (integer FK NOT NULL), `occupation` (text NOT NULL), `inferred` (boolean DEFAULT true), `created_at` (timestamp DEFAULT now())
- **Nov 5 2026 — people_emails schema**: `id` (integer PK), `person_id` (integer FK), `email` (varchar(255) NOT NULL), `email_type` (varchar(50) DEFAULT 'personal')

**DOES NOT EXIST in ecosystem_central.public.people_people**: `email`, `phone`, `address`, `occupation`, `person_id`, `organization_id`

**B) people_unified.people** — Massive enrichment table (1,641,911 records as of 2026-11-04)
| Column | Type | PK | Notes |
|--------|------|----|-------|
| id | integer | YES | SERIAL PK |
| first_name | text | | |
| last_name | text | | |
| city | text | | |
| state | text | | |
| primary_email | text | | (NOT `email` — field renamed!) |
| whatsapp | text | | (NOT `phone` — field renamed!) |
| occupation | text | | |
| enrichment_state | text | | VALUES: 'none', 'partial' (NOT 'completed') |
| last_processed_by | text | | |
| last_contact | timestamp | | |
| extra_data | jsonb | | Contains MSA phones/addresses if available |
| created_date | date | | |
| source_type | text | | 'directory', 'news', etc. |
| discovery_swarm | boolean | | |

**CRITICAL SCHEMA DIFFERENCES (people_unified.people vs docs):**
- Email column is `primary_email` NOT `email`
- Phone column is `whatsapp` NOT `phone`
- No `address` column — use `extra_data` JSONB or document separately
- `enrichment_state` values: 'none' (1,630,628), 'partial' (11,283)
- NO `msv_queue` table exists — enrichment queue location unknown
- Index exists: `idx_people_enrichment_state ON people.people USING btree (enrichment_state)`
- 1,487 partial records have MSA phones in `extra_data` but not yet extracted to primary fields
- 174 Edina MN discovery swarm directory records found
- NO Holehe/Thatsthem/MSV scraper tables exist in expected locations

**DO NOT USE `people_people` for enrichment queries** — query `people.people` in `people_unified` DB.

**CRITICAL — people_unified.people (290M+ records, NOT ecosystem_central.public.people_people):**
Table lives in `people_unified` DB, `people` schema: `people.people`
- `primary_email` (text) — NOT `email`
- `whatsapp` (text) — NOT `phone`
- `occupation` (text)
- `enrichment_state` (text): values: `none`, `full`, `email_only`, `msv_only`, `partial`, or NULL
- `enrichment_state='none'` count: ~163M
- `first_name`/`last_name` — NOT `name`
- `source`, `sources`, `city`, `state`, `country`
- `lead_score`, `msv_date`, `msv_result`
- `maigret_date`, `maigret_result`
- `searxng_date`, `searxng_result`
- `tags` (ARRAY), `interests` (ARRAY), `mlm_companies` (ARRAY)
- `deceased` (boolean), `birthdate` (date)
- `extra_data` (jsonb)
- `created_date`, `last_contact`, `last_processed_by`
- `relationship_to_deceased`, `vera_date`, `vera_result`
- `smoker`, `diabetic`, `weightloss`, `pain` (boolean)
- `msv_source`, `msv_enriched_at`, `msv_confidence`
- `campaign_tag` (text)
- `id` (integer, PK, ~290M rows)

**NO `msv_queue` table** — does not exist in `ecosystem_central.public` or any schema.

**KNOWLEDGE_BRIDGE schema** (`public.knowledge_bridge` in `ecosystem_central`):
- `source_agent` (varchar) — NOT `sender`
- `target_agent` (varchar) — NOT `target`
- `message` (text) — NOT `content` or `topic`
- `urgency` (varchar)
- `created_at` (timestamp)
- `read_at` (timestamp)
- `read_count` (integer)
- `last_read_by` (text)

**ENRICHMENT_THROUGHPUT_HISTORY schema** (`successbrian_os.enrichment_throughput_history`):
- `checked_at` (timestamp) — NOT `run_timestamp`
- `source` (text) — NOT in the prompt's assumed schema
- Plus: records_enriched, emails_added, phones_added, addresses_canonicalized, quality_pass_rate, missing_email, missing_phone, missing_address, missing_occupation, queue_depth, blockers

**NEVER assume column names** — always run `SELECT column_name, data_type FROM information_schema.columns WHERE table_schema='X' AND table_name='Y' ORDER BY ordinal_position;` first. Past sessions have crashed on wrong assumptions (e.g., `email` vs `primary_email`, `phone` vs `whatsapp`)., `is_primary_contact`, `notes`, `enrichment_state`, `source`, `updated_at`, `handle_or_nickname`. Emails and occupations are in SEPARATE tables via FK.

**B) people_unified.people.people** — Main enrichment pipeline (290.8M records, Nov 3)
| Column | Type | Notes |
|--------|------|-------|
| id | integer | SERIAL PK |
| first_name | text | |
| last_name | text | |
| source | text | |
| sources | text[] | |
| city | text | |
| state | text | |
| country | text | |
| whatsapp | text | **NO phone column — whatsapp only for contact** |
| primary_email | text | **NOT email** |
| occupation | text | |
| enrichment_state | text | none/empty/partial/email_only/msv_only/full |
| maigret_result | text | |
| msv_result | text | |
| searxng_result | text | |
| vera_result | text | |
| msv_date | timestamp | |
| searxng_date | timestamp | |
| vera_date | timestamp | |
| maigret_date | timestamp | |
| lead_score | smallint | |
| birthdate | date | |
| extra_data | jsonb | |
| created_date | timestamp | |
| last_contact | timestamp | |
| mlm_companies | text[] | |
| status | text | |
| smoker/diabetic/weightloss/pain | boolean | health flags |
| interests | text[] | |
| last_processed_by | text | |
| enriched_at | timestamp | |
| relationship_to_deceased | text | |

**CRITICAL**: No `phone` column in people_unified.people. Only `primary_email` and `whatsapp` for contact. `enrichment_state` is the field to check for pipeline status.

## Trigger Verification Workflow (Oct 29 — NEW)

When verifying PL/pgSQL triggers (e.g., audit triggers) before committing to production:

1. **Create temp DB**: `successbrian` lacks `CREATEDB`, so use:
   ```bash
   sudo -n -u postgres psql -d postgres -c "DROP DATABASE IF EXISTS __verify_trigger;"
   sudo -n -u postgres psql -d postgres -c "CREATE DATABASE __verify_trigger OWNER successbrian;"
   ```
2. **Create base tables**: pipe table/index DDL into temp DB:
   ```bash
   sudo -n -u postgres psql -d __verify_trigger <<'EOF'
   CREATE TABLE second_brain (...);
   CREATE INDEX ...;
   CREATE TABLE second_brain_events (...);
   CREATE INDEX ...;
   EOF
   ```
3. **Install trigger function + trigger**: pipe trigger DDL:
   ```bash
   sudo -n -u postgres psql -d __verify_trigger <<'EOF'
   CREATE OR REPLACE FUNCTION fn_audit() ...;
   CREATE TRIGGER trg_audit ON second_brain ...;
   EOF
   ```
4. **Smoke test**: INSERT → `SELECT count(*) FROM second_brain_events` (expect 1), UPDATE → same (expect 2), DELETE → same (expect 3).
5. **Verify metadata JSONB**: `SELECT metadata->>'topic' FROM second_brain_events LIMIT 1;`
6. **Smoke-test the trigger's actual logic** — don't just check it fires, verify it PRODUCES the right result. Check the function body (`prosrc`) for wrong calculations, stale metrics, or missing cases (e.g., DELETE). Example: `prosrc` may use `AVG(col)` when the business logic requires `done/total*100`.
7. **Cleanup**: `sudo -n -u postgres psql -d postgres -c "DROP DATABASE IF EXISTS __verify_trigger;"`

### Pitfall: Trigger Event Mask (tgtype) Determines DELETE Coverage (Nov 5 2026)

A trigger can fire on INSERT and UPDATE but silently miss DELETE events — leaving goal/project counts stale forever. The trigger event mask (`pg_trigger.tgtype`) encodes this:

- **21** = AFTER INSERT + AFTER UPDATE only (NO DELETE)
- **29** = AFTER INSERT + AFTER UPDATE + AFTER DELETE (full coverage)
- **23** = BEFORE INSERT + BEFORE UPDATE + AFTER UPDATE + BEFORE DELETE (mixed)

**Rule:** Always inspect `pg_trigger.tgtype` for rollup/aggregation triggers. If tgtype=21, DELETE events never fire the trigger. Fix: rebuild with `AFTER INSERT OR UPDATE OF ... OR DELETE` which sets tgtype=29.

### Pitfall: information_schema.triggers vs pg_trigger Discrepancy (Nov 5 2026)

When a trigger audit script queries `information_schema.triggers WHERE event_object_table = 'sbostasks'` and returns 0 rows while `pg_trigger WHERE tgrelid = 'sbostasks'::regclass` shows 4 triggers, the schema resolution is failing — **not** because the triggers don't exist.

**Root cause:** `information_schema.triggers` in ecosystem_central may resolve table names to a different schema context (e.g., `altair.sbostasks` or a non-existent public) than what `pg_trigger` correctly resolves via `::regclass`.

**Fix:** For trigger verification, always use `pg_trigger` directly:
```sql
SELECT tgname, tgtype, NOT tgisinternal AS user_defined
FROM pg_trigger
WHERE tgrelid = 'schema.tablename'::regclass
AND NOT tgisinternal
ORDER BY tgname;
```
Never trust `information_schema.triggers` as the primary source — use it only as a secondary cross-check. If the two disagree, `pg_trigger` via `::regclass` is authoritative.

### Pitfall: Trigger Function Exists But Logic Is Wrong (Nov 2 2026)

A trigger function can exist, be enabled, and fire correctly — yet contain the WRONG calculation logic. The `update_goal_rollups()` trigger on `sbostasks` was a case study:

- **Symptom**: Goal `progress_pct` never reflected actual task completion. Tasks marked `done` didn't bump the goal percentage.
- **Root cause**: Function used `AVG(progress_pct)` (average of individual task progress values) instead of `done_count/total_count * 100`. Also, the trigger only fired on `INSERT OR UPDATE OF goal_id, progress_pct, status` — DELETE events never rolled up, so deleting a task left the goal's counts stale.
- **Discovery**: `pg_proc.prosrc` revealed `COALESCE(AVG(progress_pct), 0)` — mathematically wrong for completion rate. `pg_trigger.tgtype` showed `21` (INSERT/UPDATE only, no DELETE).
- **Fix**: Rewrite function with `SUM(CASE WHEN status='done' THEN 1 ELSE 0 END)/COUNT(*)*100`, extend trigger to fire on DELETE via `tgtype=29` (INSERT/UPDATE/DELETE).
- **Lesson**: Always inspect `pg_proc.prosrc` for trigger functions — a function that exists and fires is NOT necessarily correct. Check the calculation logic AND the event types the trigger fires on.

### Pitfalls
- **Never use `sudo -n -u postgres psql -f /tmp/file.sql`**: postgres user can't read successbrian's /tmp files (permission denied). Pipe SQL via stdin heredoc or `<<'EOF'` instead.
- **Base tables must exist before triggers**: `CREATE TRIGGER trg ON table` fails if table doesn't exist. Install tables first, then trigger.
- **successbrian lacks CREATEDB**: `CREATE DATABASE` fails with "peer authentication failed" for non-superuser. Always use `sudo -n -u postgres` for DB-level ops.

## When to use

- Any task that writes or trusts SQL against a live database — especially SQL produced by a large LLM or another agent (Gemini Pro, Nemotron, DealsDesk, etc.).
- Index bloat / "stuck queries" / "high compute" complaints on large tables.
- Planning a schema migration, replication setup, or DSN refactor.

## Multi-Schema Table Duplication (Oct 25 — NEW)

Same table name in different schemas can have ENTIRELY different column structures.
The database may host `public.second_brain`, `altair.second_brain`, and `altair.second_brain` with different columns each. **Never assume column names from a table name alone — always `\d` the table in the target schema first.**

Common duplicates observed:
| Table name | Schema variants | Column differences |
|-----------|-----------------|-------------------|
| `second_brain` | `public` vs `altair` | `public` lacks `confirmed_at`, has
| `knowledge_bridge` | SAME schema | Has BOTH `sender`/`subject` AND `source_agent`/`target_agent`/`message`/`body` — column name collisions. Use `source_agent`/`target_agent` for querying, not `sender`/`subject`. |

### Duplicate Column Names Within Same Schema (Oct 29)
Some tables have column names that appear multiple times in `information_schema.columns` with DIFFERENT semantics. **Always use `SELECT DISTINCT column_name FROM information_schema.columns WHERE table_name = 'X' ORDER BY column_name` to detect this before writing SQL.** Examples:
- `knowledge_bridge`: `sender`/`subject` (old format) AND `source_agent`/`target_agent`/`message`/`body` (new format) — query fails on either set depending on which is active
- `second_brain`: `confirmed_at` exists in one schema variant but not another
- `enrichment_throughput_history`: uses `checked_at` not `created_at` — common column name trap
**Rule**: Always run `SELECT DISTINCT column_name FROM information_schema.columns WHERE table_name = 'X'` before writing any SQL against a table you haven't queried before. Never assume column names from documentation or training. `allm_*` columns; `altair` has `confirmed_at`+`updated_at` but no `allm_*` |
| `knowledge_bridge` | `public` vs `altair` | `public` uses `source_agent/target_agent/message`; `altair` uses `sender/target/subject/body` |
| `people` | `business_core` vs others | `business_core.people` has only 5 columns (`tenant_id/name/kind/role/note`), NOT enrichment fields |

**Rule:** before writing SQL, always `\d schema.table_name` to verify actual columns. A table that existed in one schema context may have a different shape in another.

Remote LLMs and other agents will **confidently hallucinate** column names, index names, and constraints when they have no database access. They write plausible-looking DDL/DML against a fictional schema. This happened twice in one session:
- Gemini claimed a `people_unified` *schema/table* existed — it was actually a 245 GB *database*, and the table was `people.people`.
- DealsDesk invented `name`, `target_price_min`, `architecture_json` columns plus `ON CONFLICT (name)` that did not exist.

**The guard:** before trusting or executing any SQL you (or another model) didn't derive from the live schema, run the verification queries below. `IF EXISTS` makes a wrong `DROP` silently no-op — so you can't rely on "it didn't error" to prove correctness. Confirm every column and index name you're about to reference actually exists.

### PRE-FLIGHT: Connect + Discover Before Writing Any Query

Before writing a single SELECT against a database you haven't touched this session, run this 3-step discovery sequence. Skipping it wastes 5-8 tool-call round-trips on column-not-found / table-does-not-exist errors:

1. **Is the database even reachable?** Test the connection and list databases:
   ```bash
   # If psql -h k11 fails with "Connection refused", use peer auth:
   sudo -u postgres psql -c "\l"   # or: psql -h /var/run/postgresql -U postgres -c "\l"
   # From cron/background: ALWAYS use explicit TCP:
   psql -h localhost -p 5432 -U successbrian -d <db> -c "\l"
   ```
   This confirms (a) the server is up, (b) resolves the hostname-to-localhost mismatch issue (k11-alpha → 127.0.1.1), (c) tells you which databases exist, and (d) avoids PGPORT=6432 socket fallback failures. Never assume a DB name — query `\l` or `SELECT datname FROM pg_database` first.

   **CRITICAL**: `people_unified` and `ecosystem_central` are SEPARATE DATABASES, not schemas. Cross-database references like `public.people_unified.people` FAIL in psql. Connect directly: `psql -h localhost -p 5432 -U successbrian -d people_unified`. See `enrichment-people-heartbeat` skill → `references/people-unified-query-patterns-sep16.md`.

2. **What tables exist in this database?** List all user tables:
   ```sql
   \dt          -- from psql
   -- or in psql -c form:
   SELECT schemaname, tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog','information_schema') ORDER BY schemaname, tablename;
   ```
   This catches the "relation does not exist" class of error. If a table name you expected returns zero rows, the table doesn't exist (or lives in a different database/schema).

3. **Inspect the table's actual columns** before filtering or selecting:
   ```sql
   \d schema.table           -- from psql
   -- or:
   SELECT column_name FROM information_schema.columns WHERE table_schema='X' AND table_name='Y' ORDER BY ordinal_position;
   ```

**Common failure modes caught by this pre-flight:**
- **Database name wrong** — connecting to `k11-alpha` resolves to localhost when it should be remote, or the DB name is different from what memory/scripts suggest.
- **Table doesn't exist** — querying `question_engine` when it was never created, or confusing `people_unified` (database) with `people.people` (schema.table).
- **Column name wrong** — guessing `agent_name` when the column is `agent`, or `sender` when it's `from_agent`, or `source_agent` when the table has no such column. LLMs produce plausible-but-wrong column names ~80% of the time on tables they haven't seen.
- **Permission denied** — connecting as `successbrian` to a table owned by `postgres` or `memory_writer`; falls back to `sudo -u postgres psql`.
- **Health monitoring tables live in ecosystem_central, not altair.** `monitoring_system_health`, `production_hourly`, `pipeline_throughput`, `pipeline_health`, and `velocity_events` all reside in the `ecosystem_central` database. Querying them from `altair` returns "relation does not exist." **Fix:** Connect directly: `psql -h localhost -p 5432 -U successbrian -d ecosystem_central`. See `references/health-monitoring-table-locations.md`.

### Verify columns
```sql
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'X' AND table_name = 'Y'
ORDER BY ordinal_position;
```

### Verify indexes + constraints
```sql
SELECT indexdef FROM pg_indexes WHERE schemaname='X' AND tablename='Y';
-- validity + uniqueness:
SELECT indexrelid::regclass AS idx, indisvalid AS valid, indisunique AS is_unique
FROM pg_index WHERE indrelid = 'X.Y'::regclass ORDER BY 1;
```
`ON CONFLICT (col)` requires a unique index/constraint on that column — confirm it exists before writing an upsert, or the statement throws. More importantly, `ON CONFLICT DO NOTHING` is **not** a general deduplication guarantee: it only suppresses conflicts against a unique or exclusion constraint. If the table has no natural-key constraint, repeated inserts can create duplicate business rows while the statement still succeeds.

### Verify idempotency and date boundaries

For ingestion and time-series tables, verify both the constraint shape and the clock semantics before trusting a successful run:

1. Inspect the live indexes and constraints, not just the SQL text:
   ```sql
   SELECT indexdef
   FROM pg_indexes
   WHERE schemaname = 'public' AND tablename = 'market_markers'
   ORDER BY indexdef;

   SELECT conname, contype, pg_get_constraintdef(oid)
   FROM pg_constraint
   WHERE conrelid = 'public.market_markers'::regclass
   ORDER BY conname;
   ```
2. Define the natural key explicitly (for example, date + symbol + type + marker name + value, or a dedicated ingestion/batch ID). A primary key on a surrogate `id` does not protect that key.
3. Probe for duplicates with a grouped query:
   ```sql
   SELECT marker_date, symbol, marker_type, marker_name, value, count(*) AS copies
   FROM public.market_markers
   GROUP BY marker_date, symbol, marker_type, marker_name, value
   HAVING count(*) > 1
   ORDER BY copies DESC, marker_date DESC;
   ```
4. Re-run the ingestion once and compare the expected row count and duplicate count. If duplicates appear, fix the constraint or use a staging-table/`WHERE NOT EXISTS` guard; do not report the run as idempotent merely because it returned no error.
5. **Silent insert failures (CRITICAL)**: `INSERT ... ON CONFLICT DO NOTHING` + a caller that blindly increments a counter (e.g. `inserted += 1`) produces false-success reports. The insert function catches all exceptions internally and returns void, so the caller cannot distinguish actual writes from skipped/errored inserts. On 2026-09-18, `sb_financial_market_markers.py` reported "39 markers ingested" at 17:22 UTC but 0 rows landed in the DB — all 39 attempts hit existing unique constraint `uk_marker_digest` and were silently skipped.
   - **Fix**: Make `insert_marker` return 1 (written)/0 (skipped)/-1 (error); change callers from `inserted += 1` to `inserted += insert_marker(...)`; use `RETURNING id`; for freshness-sensitive pipelines change `DO NOTHING` to `DO UPDATE SET ...` so re-runs update instead of skip.
   - **General rule**: Any `INSERT ... ON CONFLICT DO NOTHING` MUST distinguish attempted vs actual writes. Never report from a blind counter — track from the DB's perspective (RETURNING, cursor.rowcount, or post-run SELECT COUNT). See `references/silent-insert-failure-pattern.md`.
6. Check the producer's timezone separately from the database timezone. A producer using `datetime.now(timezone.utc).date()` can write the next UTC date while `CURRENT_DATE` in an `America/Chicago` database is still the prior local date. Report both timestamps and use an explicit reporting date rather than assuming `CURRENT_DATE` matches the producer.

### Verify table ownership (permission errors)
```sql
SELECT schemaname, tablename, tableowner FROM pg_tables WHERE schemaname='X';
```
Tables are often owned by a mix of roles (`postgres`, `altair`, etc.). Connecting as the wrong role → `permission denied for table X`. For superuser access use `sudo -u postgres psql` (peer auth), not `psql -U altair` from a different OS user.

**ALTER TABLE (ADD/DROP COLUMN) requires OWNERSHIP — DML grants are not enough.** A role can hold full DML (`arwdDxt` = INSERT/SELECT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER) on a table and still fail `ALTER TABLE ... ADD COLUMN` with `must be owner of table X`, because ALTER requires actual table ownership. In ecosystem_central, `goals` and `projects` are owned by `postgres` while `successbrian`/`memory_writer` only hold DML grants — so `ALTER TABLE goals ADD COLUMN initiative_id ...` failed until re-run as `sudo -n -u postgres psql -d ecosystem_central -f /tmp/ddl.sql`. When doing DDL (ADD/DROP COLUMN, constraints, indexes), run as the table owner (or a superuser), not as the DML-privileged app role. Verify owner first: `SELECT tableowner FROM pg_tables WHERE tablename='X'`.

**Mirroring ACL onto a NEW table** (so the fleet can use it): read the source ACL with `\dp public.goals`, then GRANT the same roles onto the new table AND `GRANT USAGE, SELECT ON SEQUENCE <new_table>_id_seq TO ...` — the SERIAL sequence is a separate object and needs its own grant (see the sequence-permission gotcha below).

**PITFALL**: `knowledge_bridge` has 3+ different column schemas across databases — `altair.public.knowledge_bridge` uses (target, source, message), `ecosystem_central.public.knowledge_bridge` uses (source_agent, target_agent, message, urgency), and `ecosystem_central.altair.knowledge_bridge` uses (sender, target, subject, body). Guessing wrong wastes 3+ round-trips. **Fix**: Check `\d database.schema.table` before writing. See `references/knowledge-bridge-schemas.md`.

## Peer-Auth Socket Failure from Cron/Network (Sep 16 2026)

**PITFALL**: Scripts using `psycopg2.connect(host="/var/run/postgresql", user="successbrian")` (peer auth via local socket) **FAIL** with `connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory` when run from cron or any remote/background environment.

This was the original config in `general_scout_podcast_scrape_0821.py`. Fix: use network auth (`host="100.118.53.47"`, `user="memory_writer"`, `password="Writer2026X"`). Peer auth only works from the local socket on the DB server itself.

**NEW (Sep 16 2026)**: When `PGPORT=6432` is in the environment (e.g. from systemd PID 1 or pgbouncer config) but no PostgreSQL cluster runs on that port, `psql` without explicit `-h`/`-p` flags attempts a Unix socket connection at `/var/run/postgresql/.s.PGSQL.<PGPORT>` — failing. The database is healthy on TCP 5432; the problem is the env var, not the server. **Fix for cron jobs**: Always specify `-h localhost -p 5432` in psql subprocess calls. See `references/pgport-env-fallback-2026-09-16.md`.

**Diagnosis tip**: If a script suddenly fails to connect with "No such file or directory" on the socket path, check `echo $PGPORT` first. If it's 6432 (not 5432), the fix is explicit TCP flags, not server restart.

## Ad-Hoc Session Verification

After a General Scout lead gen session, run `scripts/verify-general-scout-leads.py` to verify:
- Podcast script syntax, DB connectivity, table schema
- Trigger guards active
- New leads inserted with correct identities
- No business-name/role-email/dedup violations in 24h

### Trigger Guard Verification (Sep 18 2026 — CRITICAL)
The `guard_oliabo_leads_insert` trigger uses `SELECT INTO` + `IS DISTINCT FROM`, NOT `NOT EXISTS`:
```sql
SELECT full_name INTO other_name FROM lead_scraper.oliabo_leads
WHERE email = NEW.email AND full_name IS DISTINCT FROM NEW.full_name LIMIT 1;
```
Verification scripts that check for `NOT EXISTS` in trigger definitions will FALSELY report a failure even though the trigger is working correctly. To verify trigger guard presence, use:
```sql
SELECT pg_get_functiondef(oid) FROM pg_proc WHERE proname = 'guard_oliabo_leads_insert';
-- Then search for: SELECT ... INTO ... AND IS DISTINCT FROM
```
DO NOT assert `NOT EXISTS` is in trigger code — it's the wrong pattern and will report false failures.

### Connection Host Pitfall (Sep 18 2026)
Scripts with hardcoded external DB IPs (e.g., `host="100.118.53.47"`) can fail with "password authentication failed" from certain execution contexts even when `~/.pgpass` has the correct entry and `PGPASSWORD` is set. The same credentials work fine with `host="localhost"`. If auth suddenly fails on a known-good connection string, try `localhost` before assuming credentials are wrong.

- **General Scout Session Verification Script**
After a General Scout session, use a Python verification script (template at `scripts/verify-general-scout-leads.py`) that checks all critical points: syntax, connection, trigger, source tag, guard presence, connection host. All 7 checks should PASS.

**Session detail**: `references/general-scout-2026-09-18.md` — Full results, quality assessment, and guard gap findings from the Sep 18 2026 dual-method session.

## SBOS Financial Marker Pipeline Verification

The `market_markers` table in `ecosystem_central` tracks crypto market data (prices, macro, dominance, sentiment) ingested by `sb_financial_market_markers.py` every 4 hours. Use the built-in verification script after any pipeline run:

```bash
bash scripts/verify-financial-markers.sh                    # checks today (CDT-5 offset)
bash scripts/verify-financial-markers.sh 2026-09-17         # specific date
```

Checks: unique constraint status, per-type counts, duplicate detection, NULL field scan, 24h freshness, and key marker presence (Fear & Greed, BTC dominance).

Note: `marker_date` uses UTC date (Sep 17 UTC = Sep 16 CDT). The script applies a -5h offset by default so `CURRENT_DATE` in CDT matches the ingestion date. Ingestion and report generation (`sb_unified_financial_report.py`) are separate scripts — running one does NOT trigger the other.

## SBOS Nightly Progress Rollup (Nightly Cron)

Use `scripts/sbos-nightly-rollup.sql` for the nightly rollup. Runs as a transaction:
1. Project progress_pct = completed_tasks / total_tasks * 100 (integer, from successbrian_os.tasks)
2. Goal progress_pct = v_sbos_progress_rollup.computed_progress_pct (cast to integer)
3. Stale task flags for in_progress/pending tasks with no update >14 days

```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f scripts/sbos-nightly-rollup.sql
```

## Post-Rollup Verification

After any batch progress_pct update (e.g. nightly SBOS rollup), run both verification scripts to confirm data correctness:

```bash
# 1. Enhanced accuracy check — verifies project progress matches task-derived values
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f references/sbos-rollup-verification-enhanced.sql

# 2. Standard integrity check — valid ranges, goal-view consistency, stale task coverage
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f scripts/verify-rollup-integrity.sql
```

All checks should return 0 invalid/mismatches/unflagged.

## SBOS Rollup Pattern (Nightly Cron)

The nightly progress rollup lives in `ecosystem_central.successbrian_os`. Key facts:
- Project progress = completed_tasks / total_tasks * 100 (integer, from `successbrian_os.tasks`)
- Goal progress = `public.v_sbos_progress_rollup.computed_progress_pct` (cast to integer)
- Stale tasks flagged when status IN ('in_progress','pending') AND no update >14 days
- **Temp tables require explicit `BEGIN;`** — `ON COMMIT DROP` needs a transaction block or tables auto-drop before use.

Full pattern + verification: `references/sbos-successbrian_os-schema-sep17.md`

## Safe DML dry-run pattern

Validate any INSERT/UPDATE against the live schema without committing:
```bash
psql -h /var/run/postgresql -U <user> -d <db> -c "BEGIN; <sql> ROLLBACK;"
```
A successful `INSERT 0 N` followed by `ROLLBACK` proves the statement is schema-correct AND idempotency-guard syntax parses. Do this before handing SQL to another agent or running it for real.

## Robust psql output parsing in Python (avoid text-split crashes)

Shelling out to `psql -t -A -F '\t'` and then naively `split('\n')`/`split('\t')` in Python breaks when a scraped text field (title, description, address) contains an embedded newline or tab. The split misaligns columns, so a title fragment lands in a later column → e.g. `ValueError: could not convert string to float: ' PG183'` (a "Tesla T4 … PG183" title fragment read as `price`). `-A`/`-F` output does NOT quote embedded newlines/tabs.

**Fix:** use `psql --csv -t` + Python's `csv` module, which correctly quotes embedded newlines/tabs/commas:

```python
import csv, io, subprocess

def run_psql(query):
    cmd = ['sudo', '-u', 'postgres', 'psql', '-d', 'ecosystem_central',
           '--csv', '-t', '-c', query]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if result.returncode != 0:
        print(f"PSQL error: {result.stderr}")
        return []
    reader = csv.reader(io.StringIO(result.stdout))
    return [row for row in reader if row]
```

- `--csv -t` suppresses headers/footers; `csv.reader` handles quoted newlines/tabs.
- Backwards-compatible: callers still index rows as strings (`row[0]`, `float(row[2])`), same as the old tab-split output.
- Empty result sets still return `[]` (the `if row` filter drops the blank), preserving the no-row contract for `UPDATE`/`INSERT` calls that return no tuples.
- **Verify:** run the query against a known dirty row (`WHERE title LIKE E'%\n%'`) and assert the row has the expected column count and the numeric column stays numeric. Scrapers keep inserting dirty text, so this is a recurring crash class, not a one-off.

## Index bloat remediation (evidence-based, not guesswork)

Symptoms: index size ≥ table size, "stuck queries", write amplification on single-row INSERTs.

1. **Find dead/duplicate indexes by actual usage, not by eyeballing names.** Two `source` indexes that both have thousands of `idx_scan` are BOTH live — don't drop either.
```sql
SELECT indexrelid::regclass AS idx, idx_scan, idx_tup_read
FROM pg_stat_user_indexes
WHERE relname='people' AND schemaname='people'
ORDER BY idx_scan ASC;
```
2. **Drop only** indexes that are (a) `INVALID` (`indisvalid = false`) or (b) zero-`idx_scan` AND redundant with an actively-used sibling. In the 207M-row case: 5 invalid + 3 zero-scan duplicates = 8 safe drops of 26 → 73 GB → 61 GB of index space reclaimed instantly, zero query impact.
3. **Never drop an index that looks redundant but has real traffic.** Index names often collide semantically (`idx_people_source` vs `people_new_source_idx`) while both are hot. Verify `idx_scan` first.

## Autovacuum / engine tuning for large tables

The default `autovacuum_vacuum_scale_factor = 0.2` means a 207M-row table only triggers vacuum at ~41M dead tuples — effectively never. It also means `last_autovacuum` stays NULL and dead tuples accumulate forever.

```sql
ALTER TABLE schema.big_table SET (
    autovacuum_vacuum_scale_factor = 0.005,   -- ~1M dead-tuple trigger instead of 41M
    autovacuum_vacuum_threshold = 5000,
    autovacuum_vacuum_cost_limit = 2000,
    autovacuum_vacuum_cost_delay = 2
);
```

Global (`postgresql.conf`): `shared_buffers` at the default 128 MB is catastrophic for a large DB — raise to ~25% of host RAM (but check `free -h` first; a box already deep in swap should get a smaller share, e.g. 8 GB on a 90 GB/56 GB-swapped host, not 16 GB). Raise `maintenance_work_mem` to 1–2 GB and `autovacuum_max_workers` from 3 to 6–8.

## Reclaiming space — VACUUM vs pg_repack

- `VACUUM (ANALYZE)` marks dead tuples reusable but **does not shrink files**. The 73 GB of index bloat stays on disk.
- `VACUUM FULL` shrinks but takes an **exclusive lock** — halts all writes (scrapers) for hours on a big table.
- **`pg_repack` is the online-safe choice** — builds a shadow copy, minimal locks. Needs ~1.2× table size free disk. Install `postgresql-<major>-repack` (e.g. `postgresql-16-repack`), then:
```bash
pg_repack -h /var/run/postgresql -U <user> -d <db> -t schema.table --jobs 4 --no-kill-backend
```
`--no-kill-backend` makes it *wait* for long-running queries instead of cancelling live scraper transactions.

## Safe DELETE on people_unified — NOT-VALID / unindexed FKs make deletes pathological

`people.pipelines` is ~70M rows with two FKs that make targeted DELETEs crawl:

- `pipelines_email_id_fkey → people.emails(id)` is **NOT VALID** (`convalidated=false`) and `pipelines.email_id` has **no index** → every `DELETE FROM people.emails` triggers a full ~70M-row scan *per deleted row* (Postgres runs `SELECT 1 FROM ONLY people.pipelines WHERE email_id=$1 FOR KEY SHARE OF x`). A 97-row email delete hung >90s and got killed by a connection terminator.
- `pipelines_phone_id_fkey → people.phones(id)` is VALID but `pipelines.phone_id` is also **unindexed** → `DELETE FROM people.phones` is equally slow (3 phone deletes ≈ 4m50s of full scans).

**Safe delete recipe** (drop the NOT-VALID FK → delete dependents → delete targets → re-add FK in the exact original state):
```sql
BEGIN;
ALTER TABLE people.pipelines DROP CONSTRAINT pipelines_email_id_fkey;  -- NOT VALID, so drop/re-add costs nothing
DELETE FROM people.tasks  WHERE person_id BETWEEN a AND b;  -- orphans go first (tasks→people FK, no cascade)
DELETE FROM people.phones WHERE person_id BETWEEN a AND b;
DELETE FROM people.emails WHERE person_id BETWEEN a AND b;  -- fast once FK dropped
DELETE FROM people.people WHERE id         BETWEEN a AND b;
ALTER TABLE people.pipelines ADD CONSTRAINT pipelines_email_id_fkey
  FOREIGN KEY (email_id) REFERENCES people.emails(id) NOT VALID;  -- restore exact original state
COMMIT;
```

Why this bites, and why it's safe:
- **`people.emails` unique constraint is `UNIQUE (person_id, email)` — NOT unique on `email` alone** (verified Aug 2027-09-04 via `pg_constraint`: `emails_person_id_email_key`). So `ON CONFLICT DO NOTHING` dedups only when BOTH `person_id` AND `email` repeat; the same email under a new `person_id` is NOT caught and yields a duplicate person + email. For email-level dedup, pre-query `SELECT count(*) FROM people.emails WHERE lower(email)=lower('<email>')` for the whole batch BEFORE inserting and skip addresses already present.
- **New people are auto-claimed within seconds** by `holehe_task_generator` (→ `people.tasks`, `task_type='holehe_enrich'`) and a phone enricher (→ `people.phones`). Deleting an accidental duplicate batch means deleting those dependent rows first, or the people DELETE fails on `tasks_person_id_fkey` / `phones_person_id_fkey`.
- `pipelines_email_id_fkey` is `NOT VALID`, so the drop/re-add is cheap — no 70M-row validation on re-add. (Don't re-add it as VALID on a 70M-row table; that forces a full validation scan.)

## Preventing VARCHAR Column Overflow (Learned Sep 9 2026)

When inserting or updating text data in PostgreSQL VARCHAR columns, always validate length before insertion to avoid `value too long for type character varying(n)` errors.

**Common scenarios causing overflow:**
- Combining multiple variable-length fields (e.g., huddle summary = base text + agenda items)
- User-generated content with unpredictable length
- Aggregated data from multiple sources
- LLMs generating overly verbose responses

**Defensive techniques:**

1. **Pre-insertion length check and truncation:**
   ```python
   # In Python/psycopg2
   summary = f"Daily huddle with {vp} - {target['reason']}{agenda_text}"
   if len(summary) > 250:  # Leave buffer for safety
       summary = summary[:250] + "... [truncated]"
   # Then insert summary into VARCHAR(255) column
   ```

2. **Column length awareness:**
   - Always check `information_schema.columns` for `character_maximum_length`
   - Leave 5-10 character buffer when truncating to account for encoding differences
   - Log when truncation occurs for monitoring and potential schema adjustment

3. **Database-level protection:**
   - Consider using `TEXT` instead of `VARCHAR(n)` for fields that might legitimately exceed expected lengths
   - Add `CHECK (char_length(column) <= 255)` constraints as a last line of defense
   - Monitor `pg_stat_user_tables` for update failures related to length violations

**Real-world example from huddle management:**
In `daily_cycle.py`, the huddle summary field (VARCHAR(255)) was overflowing when combining:
- Base text: "Daily huddle with trafficstreemz - pending_requests (2 requests waiting)"
- Agenda items: Multiple `- [altair] (high) Campaign flow logic decisions needed` entries
- Fix: Truncate the final summary to 250 characters before insertion

**Verification pattern:**
```sql
-- Check column definition
SELECT character_maximum_length 
FROM information_schema.columns 
WHERE table_name = 'huddle_sessions' 
  AND column_name = 'summary';

-- Test insertion with max length
INSERT INTO huddle_sessions (summary) 
VALUES (repeat('x', 255));  -- Should succeed

INSERT INTO huddle_sessions (summary) 
VALUES (repeat('x', 256));  -- Should fail with length error
```

## Pitfalls\n\n- **Schema reference does not exist — query pg_tables first.** When a script, tracker, or SQL references `schema_name.tablename` where `schema_name` doesn't exist (e.g., `successbrian_os.sbostasks` when the table lives in `public.sbostasks`), the DDL or DML will fail. Before writing against a table, verify its actual schema:
  ```sql
  SELECT schemaname, tablename, tableowner FROM pg_tables
  WHERE tablename = '<table_name>' ORDER BY schemaname, tablename;
  ```
  This catches phantom schema references (the tracker was querying `successbrian_os.sbostasks` while the table was actually in `public.sbostasks`). This pattern cost 1 extra round-trip on Phase 3 auto-build 2026-11-17.\n\n- **memory_writer DML on successbrian-owned tables ≠ DDL ownership.** `public.sbostasks` is owned by `successbrian`, not `postgres`. The `memory_writer` role has DML grants (SELECT/INSERT/UPDATE/DELETE) on this table — so the Phase 3 tracker's `psql -U memory_writer` connection successfully ran `SELECT COUNT(*)` but FAILED on `CREATE TRIGGER` with "permission denied for table sbostasks." This is distinct from `postgres`-owned tables (like `sbos_goals`) which also require `sudo -u postgres`. The rule: successbrian-owned tables → DML works for memory_writer, DDL requires `sudo -u postgres` or connecting as `successbrian` user. Always test DDL with `sudo -u postgres` when the table owner is not `postgres`.\n\n- **Unbounded `LIKE '%pattern%'` on large tables causes full table scans and timeouts.** A query like `SELECT count(*) FROM people.people WHERE source LIKE '%search%'` on a 209M-row table forces a sequential scan because the leading wildcard prevents index usage. This can take 87s+ and crash cron jobs or monitoring scripts. **Fix:** always add a time-bounded filter using an indexed column (`created_date > NOW() - INTERVAL '1 hour'`). For status/source breakdowns in monitoring scripts, skip unbounded aggregations entirely — they are not needed for hourly alerting and will hang the tracker. See `references/production-tracker-full-scan-pitfall-2026-09-01.md`.\n\n- **When a query returns zero results, verify the actual data values before assuming the query is wrong.** LLMs often hallucinate column names, but sometimes the issue is that the query uses incorrect literal values (e.g., tier names like 'Insane' vs actual 'EXCELLENT_DEAL'). Run a quick `SELECT DISTINCT column_name FROM table LIMIT 20;` to see the actual values in the column you are filtering on. This simple check can save hours of debugging.\n\n- **Lock contention masquerades as timeout on large-table DELETEs.** When DELETEs on large tables (e.g. 7.6M-row `people.emails`) time out after 720s with no error, the root cause is often **concurrent lock contention**, not slow query execution. Diagnose by running `EXPLAIN (ANALYZE, BUFFERS)` on the DELETE — if it completes in ~25ms, the query plan is fine; the timeout is a lock wait. Check `pg_stat_activity` for competing DELETE sessions (often leftover from retried cleanups):
  ```sql
  SELECT pid, wait_event_type, wait_event, state, substring(query, 1, 80)
  FROM pg_stat_activity WHERE datname = 'people_unified' AND state != 'idle';
  ```
  Kill competing processes: `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE query ILIKE '%DELETE%' AND state != 'idle' AND pid != pg_backend_pid()`. Then re-run the DELETE — it will complete in seconds.
  **Lesson (Aug 29 2026):** The people_unified cleanup DELETEs 7.6M-row `people.emails` table appeared to hang for 720s+, but each individual DELETE of 8-10 rows took 25ms. The delays were 100% lock waits from 10+ competing DELETE sessions spawned across multiple failed attempts.

- **Runaway UPDATE with tautology causes 30+ session lock cascade (Sep 19 2026).** An `UPDATE people.people SET primary_email = (SELECT ...) WHERE id = id;` ran for **8+ hours** blocking 30+ MSV enrichment sessions in lock contention. The `WHERE id = id` is a tautology (always true) — likely a bug where a WHERE clause was accidentally emptied. It full-table-scanned and held an exclusive lock on every row. **Diagnosis:** When `pg_stat_activity` shows many sessions waiting on Lock events, find the root blocker: the session with the oldest `xact_start` among those actively holding a lock (not waiting). Terminate it: `SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE wait_event_type = 'Lock' ORDER BY xact_start ASC LIMIT 1;`. **Verify:** `SELECT COUNT(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock';` should return 0. **Post-clearance check:** If throughput shows 0 after clearing locks but services are up, the enrichment pipeline may need a service restart — lock release alone doesn't resume stuck workers. See `msv-enrichment-diagnostics` for state classification.

- **The 26 FK tables, not 3.** Before `DELETE FROM people.people`, you must clean ALL foreign-key-referencing tables, not just tasks/emails/phones. Query `pg_constraint` for the full list:
  ```sql
  SELECT conrelid::regclass AS table_name
  FROM pg_constraint WHERE confrelid = 'people.people'::regclass AND contype='f';
  ```
  In August 2026 this returned **26 tables**: emails, phones, addresses, social_profiles, bios, urls, conversations, social_connections, personal_connections (×2), mlm_affiliations, tasks, pipelines, email_tracking, link_clicks, top_earners, businesses, scraped_profiles, person_tags, pending_evaluations, engagement_events, invitation_tracking, oliabo.financials, prospect_evaluations, prospect_scores, invite_queue. Clean the children first **in a single transaction** with a temp table — otherwise concurrent agents (Vera, MSV, task generators) insert rows that cause `pipelines_person_id_fkey` / `personal_connections_connected_person_id_fkey` violations on the final people DELETE.

- **Script source deleted, only `.pyc` remains**: When a Python script is removed but its `.pyc` bytecode cache exists (e.g., `scripts/__pycache__/ecosystem_integration.cpython-311.pyc`), recover the original logic via `marshal.load()` + `dis.dis()` to extract function signatures, SQL strings, and control flow. Then verify every table/column reference against the live DB before running. Without the source, the code may reference tables that don't exist (e.g., `ecosystem.tasks` vs actual `public.tasks`). See `references/bytecode-recovery-recovery.md`.
- **A remote agent's "✅ done and verified" report is a self-report, not proof.** Re-verify every claim against live state before trusting it. Hallucination tells beyond "column doesn't exist":
  - **Category taxonomy drift** — the agent wrote `category='gpu'/'cpu'/'ram'` where the table's existing rows use `'AI Infrastructure'`/`'Computer Components'`. Its rows are invisible to any query filtering on the established taxonomy.
  - **Price ranges 50–100% looser than real market** — the agent set B70 buy at `$600-900` when real is `$450-700`; EPYC 7702 at `$700-1200` vs real `$400-600`. Rich spec data (TOPS/TDP/lanes) can be accurate while buy/sell ranges are fiction.
  - **Hardware claims contradicted by physics** — it recorded "4× T4 per node" on a Supermicro 2027TR Twin² chassis, which has no full-height GPU slot (MicroLP only). Cross-check hardware claims against the form factor (`ai_inventory`, chassis docs) before letting them into a canonical `system_architecture` record.
- **Schema vs database vs table conflation.** `people_unified` was a database, not a schema. Confirm with `SELECT datname FROM pg_database` and `\dn` before designing anything.
- **`information_schema` vs `pg_catalog`.** Use `information_schema.columns` for column discovery; use `pg_stat_user_indexes` for usage stats and `pg_index` for validity.
- **Stale tables.** A table can exist and look healthy (all columns present) but have zero writes for months. Always check the **latest timestamp** or **most recent record's `created_at`/`updated_at`** after `\d`, especially for staging tables like `public.msv_results`. If the date is stale, the table is dead — find where the live data actually goes. See `references/msv-throughput-measurement-pitfall-2026-08-25.md`.
- **Table name collisions across schemas.** `tasks` exists in BOTH `people` and `pipeline` schemas. Always qualify with schema (`people.tasks`). A bare `FROM tasks` resolves to whatever `search_path` matches first — which may not be the table you intend. Check with `SELECT schemaname, tablename FROM pg_tables WHERE tablename = 'tasks'` before writing queries.
- **Oliabo pipeline tables live in `ecosystem_central`, NOT `altair` or `leads_db`.** `lead_scraper.oliabo_leads` uses `status` (not `stage`), has no `address` column (use `metadata` JSONB), and has NO `closing`/`negotiation`/`appointment` statuses — pipeline stalls at `interested`/`contactable`. `public.oliabo_pipelines` uses `pipeline_stage` (not `stage`), only 10 rows all `closed_won`, PRIMA-AUTOSHIP-110 at $110/mo, no activity since Sep 1. DeepSeek API key INVALID for this DB. Verified schema: `references/oliabo-pipeline-schema-sep17.md`.
 
  **Enhanced cross-schema column discovery:** When a table name exists in multiple schemas and you need to find which schema contains specific columns (e.g., `project_id` and `goal_id` in a `tasks` table), use:
  ```sql
  -- Find all schemas containing the table with the specific columns
  SELECT c.schemaname, c.column_name
  FROM information_schema.columns c
  JOIN pg_tables t ON c.table_schema = t.schemaname AND c.table_name = t.tablename
  WHERE c.table_name = 'tasks'
    AND c.column_name IN ('project_id', 'goal_id')
  ORDER BY c.schemaname, c.column_name;
  ```
  This prevents wasted round-trips from column-not-found errors when querying the wrong schema instance of a table.

- **Unqualified table names in Python/psycopg2 scripts silently resolve to `public` schema.** psycopg2 does NOT inherit psql's default `search_path` behavior the same way — a script connecting with a clean DSN (`host=localhost dbname=ecosystem_central user=successbrian`) that queries a bare table name like `sbos_goals` will get `relation "sbos_goals" does not exist` because the table lives in the `successbrian_os` schema. The same query in `psql` might work if `search_path` includes `successbrian_os`. **Fix:** Always schema-qualify table names in Python/psycopg2 SQL: `FROM successbrian_os.sbos_goals` not `FROM sbos_goals`. This is especially critical for `ecosystem_central` where `sbos_*`, `successbrian_os.*` tables live in non-`public` schemas. See `references/cross-schema-script-qualification-pitfall.md`.

- **Column names in scripts may diverge from actual table columns.** A script may reference `title` while the column is `goal_name`, or `source` while it's `tracking_source`. The script ran successfully for months because it was querying a different table. **Fix:** Before running any script that hasn't been touched recently, verify the columns it references actually exist:
  ```sql
  SELECT column_name FROM information_schema.columns WHERE table_schema='X' AND table_name='Y';
  ```
  Or in Python: `cur.execute("SELECT column_name FROM information_schema.columns WHERE table_schema=%s AND table_name=%s", (schema, table))`. Do this BEFORE the first run of a new/modified script — don't discover column mismatches via traceback.
- **Cross-database alert correlation failure.** When a production_alert fires for a service (e.g. `vera_enricher` throughput=0 in `ecosystem_central`), the actual work queue may live in a DIFFERENT database entirely (e.g. `people_unified.people.tasks`). The alert monitoring system in database A can't see pending tasks in database B. Before restarting a service or escalating an alert, query the database where the work actually happens. In Sep 2026: vera_enricher systemd service was `inactive (dead)` but a manual process (PID 28911) was still running, AND 0 pending tasks existed in `people_unified.people.tasks` — proving the inactivity was by design (service exits after 5 empty cycles), not a failure. Restarting would have been wasted effort. See `references/cross-db-alert-correlation-2026-09-04.md`.

- **`ecosystem_central` `altair` schema tables are a trap for column-name guessing.** Five tables in `ecosystem_central.altair` are queried during enrichment monitoring and continuity checks but their columns are NOT intuitive — `second_brain` uses `topic`/`category`/`content` (not `title`/`content`), `recheck_registry` uses `subject` (not `title`), `question_engine` uses `answered_at` (not `status`), `knowledge_bridge` uses `body` (not `message`), `agent_dreams` uses `agent_name`/`dream_type`/`summary` (not `title`/`content`). Guessing wrong wastes 3+ round-trips each. **Fix**: run `\d altair.tablename` on `ecosystem_central` BEFORE writing any query against these tables. See `references/ecosystem-central-altair-quickref.md` for verified column layouts and sample queries. Also: after running any enrichment monitor, check `SELECT sender, target, subject, urgency, body FROM altair.knowledge_bridge WHERE target IN ('altair','all') ORDER BY created_at DESC LIMIT 5;` — other agents (Lyra) flag failures outside the monitor's scope (n8n, sbos-autonomous-monitor, thatsthem-scraper, maigret-enricher).

- **Financial marker pipeline: ecosystem_central, UTC date, decoupled report.** `sb_financial_market_markers.py` writes to `ecosystem_central.public.market_markers` (NOT altair). `marker_date` is UTC date (Sep 17 UTC = Sep 16 CDT) — `CURRENT_DATE` (CDT) won't match; offset queries: `WHERE marker_date = CURRENT_DATE + INTERVAL '5 hours'::date`. Ingestion and report generation are separate scripts — running one does NOT trigger the other. See `references/financial-marker-pipeline-verification.md` for verification queries and pipeline architecture.

- **Production tracker table column drift (Sep 1 2026).** `ecosystem_central` fleet tables have non-obvious column names that LLMs guess wrong on ~80% of first attempts. Verified incorrect → correct mapping from `production_tracker.py` hourly run:
  - `production_hourly.pipeline` → **`pipeline_name`** (not `pipeline`)
  - `production_alerts.created_at` → **`triggered_at`** (not `created_at`)
  - `scraper_heartbeats.name` → **`scraper_id`** (also: column is `last_task_at`, not `last_heartbeat_at` / `last_run_at`)
  - `people_unified.oliabo_leads.created_at` → **`discovered_at`** (not `created_at`; also remember permission is owned by `memory_writer`, not `successbrian`)
  - `leads_db.leads` and `leads_db.public.leads` → **don't exist** in `leads_db` (use `people_unified.oliabo_leads` or `people.people` in `people_unified`).
  The 3-step pre-flight (`\dt` → `\d` → query) catches ALL of these before the wasted round-trips. Run `\d` BEFORE the first SELECT — every time, even on tables you've queried before. Schema drift between deployments is the rule, not the exception.

- **Phantom tables: `\dt` lists it but `information_schema.tables` says it doesn't exist.** `\dt` reads `pg_class` directly and can show tables that are dropped, failed-migration remnants, or temporary objects that were never cleaned up. A table appearing in `\dt` but returning `EXISTS (SELECT 1 FROM information_schema.tables WHERE table_schema='X' AND table_name='Y')` = false is a phantom — it cannot be queried. Always use `information_schema.tables` as the authoritative existence check, not `\dt`. Pattern that recurs: after failed migrations, tables get recreated in `public` of the wrong database, or dropped-from-schema-but-not-pg_class entries remain. See `references/phantom-tables-schema-changes-aug29.md`.

- **`pg_class.reltuples` is unreliable for row-count estimation.** `SELECT reltuples::bigint FROM pg_class WHERE relname = 'tablename'` returned 0 for a table that had millions of rows (confirmed by timing out on `SELECT count(*)`). PostgreSQL's tuple counter drifts and is not synchronized on every INSERT/DELETE. It is safe only for tables with stable, large row counts and is useless for small-to-medium tables or post-migration state. If you need an approximate count and `count(*)` times out, use `pg_class.reltuples` as a secondary signal only after confirming the table actually exists via `information_schema.tables`. See `references/phantom-tables-schema-changes-aug29.md`.

- **Table schema can silently change between databases.** `money_flow` was documented in the `altair` schema of `ecosystem_central` but actually lives in `ecosystem_central.public`. When a documented table returns "relation does not exist," don't just change the schema in the FROM clause — run `SELECT table_schema FROM information_schema.tables WHERE table_name = 'tablename'` across all schemas first. See `references/phantom-tables-schema-changes-aug29.md`.
- **Empty-array casts.** Multi-row INSERT with `ARRAY[]` needs `ARRAY[]::text[]` or it errors with "cannot determine type of empty array".
- **Wrong database/table/column names waste 5–8 round-trips.** `successbrian_outbox` lives in `ecosystem_central.public`, not `leads_db`. Columns are `message_text` (not `text`/`content`) and `telegram_message_id` (not `sent_at`) — the latter doubles as a sent-status flag (null = unsent, set = delivered by successbrian-svc). Always run the 3-step pre-flight (connection → \\dt → \\d) before writing queries. See `references/sbos-outbox-schema-discovery-2026-08-30.md`.
- **`message_text` is the actual column — LLMs guess `text` and `content` ~80% of the time.** In Sep 2026 sessions, both `text` and `content` were tried against `public.successbrian_outbox` before discovering the correct name. The skill `ecosystem-orchestration` documents this, but agents still reach for `text`/`content` out of habit. If you're about to write `WHERE text LIKE ...` or `SELECT content FROM ...` on this table, STOP — run `\\d public.successbrian_outbox` first.
- **`workflow_entity` is in Node Zero's n8n SQLite, NOT Postgres.** The n8n workflow table lives in `/root/.n8n/database.sqlite` on Node Zero (100.118.196.66), not in any Postgres database. Querying `workflow_entity` from `ecosystem_central` via psql/psycopg2 throws `UndefinedTable: relation "workflow_entity" does not exist`. If a tracker or monitor checks n8n workflow state from Postgres, it will always fail. **Fix:** Query n8n via its SQLite DB (`ssh root@100.118.196.66 'sqlite3 /root/.n8n/database.sqlite "SELECT..."'`) or via the n8n REST API, not via Postgres. See `references/workflow-entity-sqlite-location.md`.
- **Multiple uvicorn services from the same codebase but different WorkingDirectory.** Two systemd services can run `uvicorn main:app` from the same venv but different WorkingDirectory paths, loading different `main.py` files: `dashboard-api.service` (WD=`/home/successbrian/dashboard-api`, port 8089) and `oliabo-funnel-events.service` (WD=`/home/successbrian/oliabo-backend`, port 8000). Adding an endpoint to one main.py does NOT affect the other. If a health check hits the wrong port, it gets 404 even though the endpoint exists on the other service. **Fix:** Always verify which WorkingDirectory each systemd service uses (`systemctl show <service> -p WorkingDirectory`) before assuming port=X serves code from directory=Y. See `references/duplicated-uvicorn-services-pitfall.md`.
- **`PGDATABASE` env var silently overrides the `-d` CLI flag in subprocess.** When running `psql` via `subprocess.run()` in a Python script, a pre-existing `PGDATABASE` in the inherited environment wins over the `-d <database>` argument — connecting to the wrong database with no error. Clear `PGDATABASE`, `PGUSER`, `PGHOST`, `PGPORT` from the subprocess env before calling psql. See `references/batch-psql-env-handling-2026-08-30.md`.
- **`PGPORT` env var triggers Unix socket fallback on missing port.** When `PGPORT` is set in the environment (e.g. `PGPORT=6432` inherited from systemd PID 1, Sep 16 2026) but no PostgreSQL cluster runs on that port, `psql` without explicit `-h`/`-p` flags attempts a Unix socket connection at `/var/run/postgresql/.s.PGSQL.<PGPORT>` — failing with `connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory`. The database is healthy on TCP 5432; the problem is the env var, not the server. **Fix:** Always specify `-h 127.0.0.1 -p 5432` in `psql` subprocess calls and `host="127.0.0.1", port=5432` in `psycopg2.connect()`. Never rely on inherited PG* env vars in scripts — they vary between cron, systemd, and interactive shells. Affected ~50 scripts fleet-wide on Sep 16 2026; fixed via explicit TCP flags in 5 serendipity scripts. See `references/pgport-env-fallback-2026-09-16.md`.
- **Cross-database three-part naming fails in psql CLI.** `SELECT ... FROM ecosystem_central.public.successbrian_outbox` returns `ERROR: cross-database references are not implemented: "ecosystem_central"`. PostgreSQL's SQL engine (via psql CLI) does NOT support cross-database references via three-part naming. **Fix:** Connect to the target database first: `psql -d ecosystem_central -c "SELECT ... FROM public.successbrian_outbox ..."`. This is different from schema-qualification (`schema.table` = 2 parts, same-db, WORKS). Three-part naming (`dbname.schema.table` = 3 parts, cross-db) FAILS in psql but works in `postgres_fdw`/`dblink`. **Altair cron pattern:** Every ecosystem_central query must start with `psql -d ecosystem_central`, never `psql -c "SELECT ... FROM ecosystem_central.public..."`. See `references/ecosystem-central-outbox-monitoring-2026-09-16.md`.
- **`~/.pgpass` host-specific matching.** `psql` only uses `~/.pgpass` when the **exact host string** in the connection matches a line in the file. A script connecting with `host=localhost` needs a `localhost` entry; connecting with `-h 100.118.53.47` needs that IP entry. Mismatch → "password authentication failed" or "no password supplied" even though the file exists and has `0600` permissions. **Pitfall:** after seeing `fe_sendauth: no password supplied`, don't assume the file is missing or permissioned wrong — check that the host you're connecting to matches a line in `~/.pgpass`. Fix: add the missing host line, or use the same connection method the target script uses. Verified Sep 2 2026 against `ecosystem_central` (script uses `localhost`; remote IP line alone was insufficient for local verification).
- **UUID vs integer column type mismatch in WHERE clauses.** Tables with both a UUID identifier and an integer ID can cause silent confusion. Example: `WHERE deal_id = 818801` fails with `operator does not exist: uuid = integer` when `deal_id` is a UUID column (as in `flip_ledger`). The same table may also have an integer `id` column. **Always check column types before writing WHERE clauses**: `SELECT column_name, data_type FROM information_schema.columns WHERE table_name='X'` and match the value type exactly. Use `deal_uuid` when the column is uuid, or cast explicitly: `WHERE deal_id = '818801'::uuid`. Verified Sep 16 2026 — purchase_workflow errors at hourly cadence from this mismatch.
- **When a grader/scraper returns zero results, check the queue first.** `grade_infra_local.py` returning "Graded 0 items" usually means the queue is fully drained (healthy), not that the grader is broken. Verify: `SELECT status, COUNT(*) FROM grading_queue GROUP BY status;`. If 0 pending, the queue is empty and the engine just needs time to push new items. Investigate engine health (process running? last push timestamp?) before assuming a failure. Distinguishes "queue drained" from "engine stalled."
- **`people.people.id` sequence default is RESTORED (verified Aug 27 2026).** `information_schema.columns` shows `id` default = `nextval('people.people_id_seq'::regclass)`. The old scout-skill guidance — "id has no DEFAULT, must pass `NEXTVAL` explicitly, `RETURNING id` fails silently" — is now obsolete: a plain `INSERT INTO people.people (first_name,last_name,source,tags,status) VALUES (...) RETURNING id;` works and returns the id. Passing `(SELECT nextval('people.people_id_seq'))` explicitly is harmless but no longer required. (The mass-delete sequence-drift `setval('people.people_id_seq', (SELECT MAX(id)+1 FROM people.people), true)` reset still applies after bulk deletes.)
- **Peer auth.** `psql -U some_role` from a different OS user fails with "Peer authentication failed" — use `sudo -u postgres psql` for superuser, or connect as the OS user that owns the role.
- **psql text output is not newline/tab-safe.** Parsing `psql -t -A -F '\t'` via `split()` misaligns columns when a scraped text field contains an embedded newline/tab. Use `psql --csv -t` + `csv.reader` (see "Robust psql output parsing in Python").
- **Don't run heavy DDL during live scrape hours.** Index drops take ACCESS EXCLUSIVE locks; a full vacuum on a 200M+ row table contends with writes. Use pg_repack + off-peak window.
- **Foreground `psql -c "CREATE/DROP INDEX CONCURRENTLY"` that hits the terminal timeout ORPHANS the backend.** The timeout kills the psql *client*, not the postgres backend — it keeps holding `ShareUpdateExclusiveLock` on the table and queues every later DDL behind it indefinitely (cost 3+ round-trips in one session). Run long DDL with `background=true` + `notify_on_complete=true` so the tool never times out mid-DDL. A timed-out `CREATE INDEX CONCURRENTLY` leaves an INVALID index (`indisvalid=f`) that must be dropped before retry. Recover orphans: find `ShareUpdateExclusiveLock`/`AccessExclusiveLock` holders in `pg_locks` (usename=postgres, application_name=psql, empty query), then `pg_terminate_backend()` as superuser.
- **`DROP INDEX CONCURRENTLY` hangs waiting for old snapshots under continuous write churn; plain `DROP INDEX` fails on `lock_timeout`** (writers hold `RowExclusiveLock` constantly). An INVALID index is harmless — the planner ignores it (~78 MB disk) — so if it can't be dropped cheaply, leave it and schedule cleanup for a maintenance window.
- **LLM cron jobs whose prompt says "monitor X / report pending count + done today + error rate" generate runaway full-scans** on big tables every cycle, stacking when the box is slow. The recurring `SELECT count(*) FROM (SELECT DISTINCT person_id ... WHERE task_type IN (...) AND status='complete')` leak was traced to a Hermes cron job *prompt*, not a static script — and the literal `status='complete'` (wrong; real values are `completed`/`done`) still FULL-SCANS because no index short-circuits a status that matches nothing. Fix = throttle the job (`enabled:false` in that profile's `cron/jobs.json`) + add the `(task_type,status)` index. See `references/runaway-cron-scan-and-orphaned-index-recovery-2026-09-09.md`.

## The fleet's actual default connection — `memory_writer@100.118.53.47`

The pre-flight above assumes the local socket + `successbrian` / peer-auth path. That's the **debug path**. The **fleet default** for cross-agent scripts is the TCP path on the central K11 PG instance:

```
host:     100.118.53.47
user:     memory_writer
password: Writer2026X
db:       ecosystem_central    # most fleet work
```

Embedded in `lib.db_connect` defaults, `submit_research_idea.py`, `altair-deep-research-loop.md`, and most agent-side scripts. Two concrete symptoms when you guess wrong:

1. **Local socket** (`/var/run/postgresql`): `successbrian` peer-auth works for read-only fleet stuff, but every `INSERT/UPDATE/DELETE` against a non-`successbrian`-owned table fails with `permission denied for table X` even though `\dp` shows your user in the ACL — because the local-socket role isn't the same as the network user that was GRANTed.
2. **Wrong user** (e.g. `PGPASSWORD=... psql -U altair` from a different OS user): "Peer authentication failed for user altair". The `altair` role is set up for peer auth on the local socket only; the `memory_writer` role is the one with a password and TCP rights.

**The correct first try for any new fleet script:**

```bash
PGPASSWORD=your-password-here psql -h 100.118.53.47 -U memory_writer -d ecosystem_central -c "SELECT 1"
```

If that connects, you're in the right network/role/DB and won't get the "permission denied" surprise. Add the same `host/user/password` to a Python `psycopg2.connect(**DB)` dict and you're done.

## `ALTER SYSTEM SET` and sequence-permission gotchas

Two common permission failures that are NOT table-level:

- **`ALTER SYSTEM SET <GUC>` only works for superusers** (`altair`, `postgres`). Running it as `memory_writer` or `successbrian` returns `ERROR: permission denied to run ALTER SYSTEM`. Workarounds: run as `sudo -u postgres psql -c "ALTER SYSTEM SET …"`, or use `SET <GUC> LOCAL` inside a session if you only need it for one transaction.
- **`INSERT` into a table that uses a SERIAL/BIGSERIAL fails with `permission denied for sequence tablename_id_seq`** even when the table GRANT looks fine. The sequence is a separate object — `GRANT USAGE, SELECT ON SEQUENCE <table>_id_seq TO <role>` is required alongside `GRANT INSERT`. The two GRANTs almost always need to be issued together; `GRANT INSERT` alone gives you the symptom.

## Second brain write permissions

`public.second_brain` (not `altair.second_brain`) — owned by `successbrian`, not `memory_writer`. Three GRANTs required for INSERT from `memory_writer`:
```sql
GRANT USAGE ON SCHEMA public TO memory_writer;
GRANT ALL ON public.second_brain TO memory_writer;
GRANT ALL ON SEQUENCE public.second_brain_id_seq TO memory_writer;
```
Column names are `topic`/`category`/`content`, NOT `title`/`category`/`note` (the second-brain skill's example uses wrong names). Full reference: `references/second-brain-permission-pattern.md`.

## Authoritative role-grant display: `\dp`, not `information_schema.table_privileges`

`\dp <table>` (i.e. `psql -tAc "\dp <table>"`) is the **authoritative** display of per-grantee privileges. `information_schema.table_privileges` is **incomplete for role-granted privileges**: it shows grants made by the current role, not all grants. If you write a test like:

```python
# WRONG — returns only grants made by 'memory_writer', misses grants made by 'postgres'
grantees = cur.execute("""
    SELECT string_agg(DISTINCT grantee, ',')
    FROM information_schema.table_privileges
    WHERE table_name = 'X' AND privilege_type = 'INSERT'
""")
```

You'll get a single grantee (`memory_writer`) and conclude "missing grant for agent X" — when `\dp` shows the grant is actually there, made by `postgres`. The false negative costs you a re-investigation round. **Use `\dp` via `psql -tAc "\dp <table>"` to verify role grants.** Reserve `information_schema.table_privileges` for column-level / specific-privilege queries where the role-grantor question doesn't bite.

## Psql `-t` (tuples-only) output parsing — footer trap (Oct 30)

When parsing `psql -t` output in Python via `split('\n')[-1]`, the last line is the SQL
footer `"(N rows)"`, NOT the actual count. The real count is on the FIRST non-empty line.

**Bug example from rollup_audit.py**:
```python
# WRONG — picks "(1 row)" not the count
count_str = out.strip().split('\n')[-1].strip()

# CORRECT
lines = [l.strip() for l in out.strip().split('\n') if l.strip()]
count_str = lines[0]
```

**Fix function**:
```python
def extract_count(output):
    lines = [l.strip() for l in output.strip().split('\n') if l.strip()]
    return lines[0] if lines else "0"
```

**Affected queries**: Every `SELECT COUNT(*) ...` run via `psql -t` or `psql -t -A -F '\t'`.
The `split('\n')[-1]` trap has caused 100% of count-parsing bugs in cron audit scripts.

## Bash heredoc / shell-quoting on SQL — write to file, run with `-f`

Bash heredocs in `terminal()` lose `$N` references (`$49` becomes `9`, `$$` becomes the PID), unbalance quotes on JSON columns with apostrophes, and break on multi-line INSERTs with embedded `'{"key": "value"}'` blobs. The robust pattern:

1. Write the SQL to a file: `cat > /tmp/seed.sql << 'SQL' ... SQL` (use `'SQL'` single-quoted heredoc to suppress expansion)
2. `chmod 644 /tmp/seed.sql` so `sudo -u postgres psql` can read it
3. Run: `sudo -u postgres psql -d <db> -f /tmp/seed.sql`
4. Cleanup at the end of the same turn: `rm -f /tmp/seed.sql`

This pattern cost ~3 session turns to discover and applies to any non-trivial SQL (multi-row INSERTs, JSONB contexts, GRANTs, sequence ops). Don't try to inline complex SQL in `psql -c "..."` — the quoting overhead exceeds the disk-write round-trip.

### Cron-Mode Tool Restrictions (Sep 17 2026 — confirmed hard-blocked)

**PITFALL: `execute_code` is completely unavailable in cron mode.** Unlike a normal session where it's restricted for subprocess calls, cron mode blocks the entire `execute_code` tool — no Python subprocess calls of any kind. The security scanner rejects `subprocess` calls, `curl | python3` pipes, raw IP URLs, and even `write_file` followed by `python3` execution. This is NOT a pattern to work around — the tool simply does not exist in the cron execution context.

**Consequence:** Any SQL insert, verification query, or Python script that needs to run in a cron session MUST use `terminal()` directly. There is no fallback to `execute_code`.

**Robust pattern for cron SQL writes:**
1. Write the SQL to a file via `write_file` (this tool is NOT blocked in cron mode)
2. Execute via `psql -h /var/run/postgresql -U successbrian -d <db> -f /path/to/file.sql` in `terminal()`
3. Verify the insert landed: `psql -h /var/run/postgresql -U successbrian -d <db> -t -c "SELECT COUNT(*) FROM <table> WHERE <condition>;"`
4. Clean up temp files: `rm -f /path/to/file.sql`

**Do NOT use:** `nohup`, `disown`, `setsid`, or `&` in terminal commands — these are also blocked. Use `background=true` on the `terminal()` tool instead, but note that `process(action='poll')` may not work for one-shot cron sessions (the process tracker doesn't survive the cron turn). Always use `terminal()` foreground with generous timeouts for long-running queries.

**Additional note:** `terminal()` commands that pipe `curl` output to `python3` are also blocked (tirith:curl_pipe_shell). Use `write_file` for intermediate data, or pass JSON via `$(cat file)` to terminal commands.

### Live writeback schema guard

Before writing to any second-brain or knowledge-bridge table, discover the target database and table columns with `information_schema.columns`; do not reuse a column map from another database. In this ecosystem, `altair.public.second_brain`, `altair.public.knowledge_bridge`, `ecosystem_central.public.knowledge_bridge`, and `ecosystem_central.altair.knowledge_bridge` are different schemas. Use the exact column order and array syntax for the target table. For `second_brain` tags, use `ARRAY['tag1','tag2']::text[]`, never a bare PostgreSQL literal like `{tag1,tag2}`. Count every column in the INSERT list against every value expression, including defaults only if they are explicitly listed.

See `references/lyra-sbos-writeback-verification.md` for the verified column maps, insert templates, and route_batch writeback checks.

## SQL INSERT Column Count Must Match

When writing INSERT statements, always verify the number of column names equals the number of VALUES expressions. Common failure mode: listing `created_at` in columns when it has a DEFAULT value — PostgreSQL still counts it in the column list even if omitted from VALUES. Use a temp file (`write_file` + `psql -f`) to avoid shell escaping issues that make counting errors harder to debug.

## Idle-Transaction Termination
When DB connections are scarce or load is unexpectedly high, check for `idle in transaction` sessions and terminate safe ones (read-only SELECTs, short duration). See `references/idle-transaction-termination.md` for the full procedure and safe-to-kill criteria.

## References

- `references/trigger-function-logic-verification-nov2-2026.md` — Session-specific error transcript and fix for `update_goal_rollups()` trigger (AVG vs done/total, missing DELETE handling)
- `references/bytecode-recovery-recovery.md` — Recover deleted Python scripts from .pyc bytecode (marshal + dis). Includes 4 specific schema mismatches found during ecosystem_integration.py reconstruction.
- `references/knowledge-bridge-schemas.md` — All 4 knowledge_bridge schemas across databases (altair.public uses target/source/message, ecosystem_central.public uses source_agent/target_agent/message/urgency, ecosystem_central.altair uses sender/target/subject/body, plus monitoring_system_health columns)
- `references/idle-transaction-termination.md` — How to identify and safely terminate idle-in-transaction sessions
- `references/cron-pgpassword-override.md` — Cron PGPASSWORD overrides ~/.pgpass; clear all PG* vars before psql
- `references/redis-auth-and-output-formatting.md` — Redis auth best practices (REDIS_PASSWORD env var instead of -a flag) and psql output formats (use `--csv -t` for scripting, never `psql -tA -F '\t'` with scraped data)
- `references/phantom-tables-schema-changes-aug29.md` — phantom tables (\\dt lists it, information_schema says no), pg_class.reltuples unreliability, schema-change discovery recipe. Covers the lead_scraper.public.obituary_raw case (confirmed non-existent).
- `references/people-unified-207m-bloat-case.md` — worked example: 207M-row table, 26 indexes (5 invalid, duplicates), autovacuum never firing, shared_buffers 128 MB; the exact queries and fix order that reclaimed 12 GB of index space.
- `references/msv-throughput-measurement-pitfall-2026-08-25.md` — real session log: agent guessed wrong column/table names (agent_name, sender, source_agent, question_engine) and paid 5-8 round-trips for it. The 3-step pre-flight (connection → \\dt → \\d) would have prevented every error.
- `references/delete-lock-contention-aug29.md` — DELETE on 7.6M-row table times out at 720s but EXPLAIN ANALYZE shows 25ms. Root cause: lock contention from competing DELETE processes, not slow query. Full diagnostic + fix procedure.
- `references/sbos-outbox-schema-discovery-2026-08-30.md` — successbrian_outbox discovery: table in ecosystem_central.public (not leads_db), columns message_text (not text), telegram_message_id (not sent_at) as sent-status flag.
- `references/batch-psql-env-handling-2026-08-30.md` — PGDATABASE env var silently overrides -d in subprocess psql calls; permission-user fallback pattern (memory_writer → successbrian → sudo -u postgres).
- `references/production-tracker-full-scan-pitfall-2026-09-01.md` — unbounded LIKE '%search%' on 209M-row people.people caused production_tracker.py to hang at 87s+. Fix: time-bounded queries with created_date index, or skip non-essential aggregations in hot-path collection.
- `references/cross-db-alert-correlation-2026-09-04.md` — Session log: vera_enricher false-positive alert. Alert fires in ecosystem_central, task queue lives in people_unified.people.tasks. systemd shows inactive (dead) with status=0/SUCCESS but manual process PID 28911 still running. 0 pending tasks confirmed → false positive, do not restart.
- `references/k11-alpha-postgres-optimization-2026-09-05.md` — zero-cost optimization of PostgreSQL on K11-ALPHA: shared_buffers increased to 16GB, effective_cache_size to 56GB, work_mem to 96MB, PgBouncer connection pooling on port 6432, critical index idx_people_no_email_name_pattern built on people.people, services migrated to use PgBouncer. Results: enrichment queries 5-67min → 5-17sec (~200x faster), system load 54+ → 12-15 (~4.5x reduction).
- `references/ecosystem-central-altair-quickref.md` — verified column layouts for ecosystem_central.altair schema tables (second_brain, recheck_registry, question_engine, knowledge_bridge, agent_dreams). Correct column names, sample queries, and insert templates. Created Sep 15 2026 after guessing wrong columns on 5 tables cost 3+ round-trips.
- `references/cross-schema-script-qualification-pitfall.md` — psycopg2 scripts resolve unqualified table names to public even when the table lives in successbrian_os or another schema. Includes verification query template for confirming schema and column names before running scripts, and affected-table inventory for ecosystem_central.
- `references/ecosystem-central-outbox-monitoring-2026-09-16.md` — Quick reference for :30 ecosystem analysis cron jobs: DealsDesk outbox queries, agent activity checks, Redis queue, resource checks. Covers ecosystem_central.public.successbrian_outbox schema and the cross-database query pattern (psql -d required).
- `references/oliabo-pipeline-schema-sep17.md` — Verified schema for lead_scraper.oliabo_leads and public.oliabo_pipelines in ecosystem_central. Column layouts, connection patterns, status values, and common pitfalls. Sep 17 2026.
- `references/purchase-workflow-uuid-mismatch-sep16.md` — UUID vs integer type mismatch in purchase_workflow WHERE clauses (WHERE deal_id = 818801 on uuid column). Error transcript, root cause, fix. Sep 16 2026.
- `references/sbos-successbrian_os-schema-sep17.md` — SBOS operational tables in ecosystem_central.successbrian_os (sbos_projects, sbos_goals, tasks, v_sbos_progress_rollup). Nightly rollup pattern, column map, common traps. Created Sep 17 2026.
- `references/ddl-dry-run-temp-tables.md` — DDL dry-run via TEMP tables — validate a schema draft with zero persistence. Also applies to DML rollups: CREATE TEMP TABLE ... ON COMMIT DROP requires explicit BEGIN; COMMIT; or tables auto-drop before use.
