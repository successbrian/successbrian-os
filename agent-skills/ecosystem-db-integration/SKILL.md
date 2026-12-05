---
name: ecosystem-db-integration
description: Postgres + SQLite DB patterns for ecosystem services.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Ecosystem DB Integration — Verified Patterns

## AnythingLLM (K11-ALPHA, localhost:3001)

**Live DB:** SQLite at `/home/successbrian/anything-llm/server/storage/anythingllm.db`
**STALE SHADOW DB:** Postgres `anythingllm` on localhost:5432 — DO NOT use. Returns wrong workspace IDs and stale data.

**Critical: The root `storage/` subdirectory is a SEPARATE database the service does NOT read. Always target `server/storage/anythingllm.db` for key changes.**

**Port:** 3000 (verified Sep 2026). Verify with `ss -tlnp | grep 3000`. Previous skill text said 3001; that was incorrect.

**Working API key for Altair uploads:** `491DN2G-KGR4WP8-NSET7BH-GX0V6VG` (31 chars — Prisma silently fails for keys >31 chars)
**Meghan-Alpha key:** `brx-c2d3ce88f2dac706a6917388ca067dc5-4cba9ea17d3efe87084fa53b` — stored in the systemd unit at `/etc/systemd/system/meghan-alpha-kilocode.service`, NOT in the home-dir copy.

**HTTP API auth is BROKEN (returns HTML 401 instead of JSON).** Use SQLite direct-write fallback:
1. Write JSON to `custom-documents/<docid>.json`
2. Register in `workspace_documents` table:
```sql
INSERT INTO workspace_documents
  (docId, filename, docpath, workspaceId, metadata, createdAt, lastUpdatedAt)
VALUES (?, ?, ?, ?, ?, datetime('now'), datetime('now'));
-- metadata is JSON: {"title": "...", "description": "..."}
-- filename format: <docId>.json
-- docpath format: custom-documents/<docId>.json
```
3. Copy JSON file to `custom-documents/` on disk

**Workspace IDs (SQLite, verified Aug 31, 2026):**
| ID | Slug | Docs | Purpose |
|----|------|------|---------|
| 1 | cryptostreemz | 3 | Pre-launch |
| 2 | contactflowcrm | 3 | Pre-launch |
| 5 | gotbackup | 2 | Stale (>13mo) |
| 7 | dealsdesk | 35,000+ | DO NOT re-ingest raw docs |
| 8 | agent-ecosystem | 22 | Operational knowledge |
| 9 | hardware-fleet | 33+ | Hardware inventory |
| 11 | oliabo-campaign | 8 | Oliabo campaign |
| 13 | oliabo-lead-gen | 45+ | Active lead gen |
| 14 | oliabo-monolith | 0 | EMPTY |
| 15 | trafficstreemz | 4 | GHT funnel |
| 16 | ecosystem-archive | 108 | Archived stale docs |

**Workspace 12 (infrastructure-nodes) is EMPTY — never use it.**

## Prisma/SQLite gotcha — parameter length limits
AnythingLLM uses Prisma ORM with SQLite. Prisma's underlying `sqlite3_bind_text` fails silently for strings exceeding 31 characters in prepared statements, producing "No valid api key found" with no error in application logs. All API keys must be ≤31 chars. Generate with:
```bash
cd /home/successbrian/anything-llm/server && node -e "const uuidAPIKey = require('uuid-apikey'); console.log(uuidAPIKey.create().apiKey);"
```
**Pitfall:** The meghan-alpha key `brx-c2d3ce88f2dac706...` exceeds 31 chars. This is why the systemd unit uses it directly (bypasses Prisma) while Prisma would reject it.

## Postgres connections (ecosystem_central, people_unified, leads_db)
- Host: `127.0.0.1:5432` or via Tailscale `100.118.53.47:5432`
- User: `successbrian` (ecosystem_central, leads_db via Tailscale); `memory_writer` (people_unified localhost)
- Password: stored in `~/.pgpass`
- **Pitfall:** When invoking `psql` from Python `subprocess` or non-login shells, set `PGPASSFILE=/home/successbrian/.pgpass` in the env dict. Otherwise you get `fe_sendauth: no password supplied`.
- **Pitfall:** `psql -h /var/run/postgresql` FAILS from cron jobs (no Unix socket access). Use `source /vibecoder/.env  # PGPASSWORD from env psql -h localhost -p 5432` instead. Full workflow: `references/cron-financial-report-workflow.md`.
- **Pitfall:** `psql -h /var/run/postgresql` may negotiate a non-standard port (observed: 6432 instead of 5432 for `ecosystem_central`). Always specify `-p 5432` explicitly when targeting ecosystem databases via socket path. The socket path alone is not reliable for port selection.

### DSN search_path pitfall (Sep 2026)
**psycopg2 does NOT accept `search_path` as a DSN connection parameter.** The following DSN will fail:
```python
# INVALID - psycopg2.ProgrammingError: invalid dsn: invalid connection option "search_path"
dsn = "host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432 search_path=outreach,public"
```

**Correct approach**: Set search_path at the database level, then use a clean DSN:
```sql
-- One-time setup (run as postgres superuser)
ALTER DATABASE ecosystem_central SET search_path = outreach,public;
```
```python
# VALID - clean DSN without search_path
dsn = "host=localhost dbname=ecosystem_central user=successbrian password=postgres port=5432"
```
This applies to ALL ecosystem services using psycopg2 (outreach-sender, enrichment pipelines, scrapers, etc.). The database-level setting persists across connections and requires no code changes.

### psycopg2 parameterized query — literal `%` must be escaped as `%%`
When a parameterized query contains a literal percent sign (e.g. `ILIKE 'quick-scan%'` or
`LIKE 'foo%'`), psycopg2 treats that `%` as a parameter placeholder and raises
`IndexError: tuple index out of range` (or silently mismatches params). Escape every
literal `%` as `%%`; only the `%s` placeholders stay single-`%`:
```python
# WRONG — psycopg2 reads 'quick-scan%' as a placeholder -> IndexError
cur.execute("SELECT ... WHERE topic ILIKE 'quick-scan%' ...", (days,))

# RIGHT — literal % doubled
cur.execute("SELECT ... WHERE topic ILIKE 'quick-scan%%' ...", (days,))
```
This bit the weekly-briefing and knowledge-hygiene aggregators in the same session — always
scan new parameterized SQL for unescaped literal `%` in LIKE/ILIKE patterns before running.

**people_unified corrections (Aug 30):**
- `people.people` = schema `people` (NOT `public`), 210M rows (146GB)
- Column is `primary_email` (NOT `email`)
- Column is `created_date` (NOT `created_at`)
- `lead_scraper.people` = 0 rows (empty schema)
- Key lead sources: cslb_contractors (21994), lslbc_la_contractors (3788), fresno_search (3747)
- Email tracking: `people.email_tracking` (NOT `lead_scraper.email_events`)
- Query as: `psql -h 127.0.0.1 -U memory_writer -d people_unified`

## Prisma connection pool caching
After SQL updates, Prisma connection pools can cache stale values. For services using Prisma (AnythingLLM): the service auto-restarts via `Restart=always` unit, but systemctl restart is BLOCKED in cron jobs — wait for auto-restart or use background terminal. For raw psycopg2/python3 (Python): connections are per-query, no caching issue.

## Re-ingestion loop — CRITICAL (Aug 22-26, 2026)
DealsDesk workspace (W7) is exploding due to collector re-ingestion:
- `raw-vendor-contact-unknown` = 56,749+ copies (growing ~10K/day)
- `raw-inventory-lot-mixed-lot` = 10,167+ copies
- Total W7 docs: 106 → 67,000+
- **Do NOT add docs to W7 until dedup guard is deployed**
- The loop is in the collector process (`cd collector && node index.js`), NOT auto-watcher
- See `references/collector-dedup-guard.md` — design only, NOT deployed. Verify with `tail -5 /tmp/anythingllm-collector.log`

## DealsDesk data path
DealsDesk writes to `ecosystem_central.marketplace_listings` (PostgreSQL), NOT a separate `dealsdesk` database. The `dealsdesk_inventory.db` SQLite file holds `system_library_*` model tables only — no ranking or listing data.

## Ecosystem Central — Key Table Schemas
**Host:** `100.118.53.47:5432` (Tailscale) | **DB:** `ecosystem_central` | **User:** `successbrian`  
**Auth:** `source /vibecoder/.env  # PGPASSWORD from env` (direct; `.pgpass` may mismatch on non-login shells)

**Schema inspection always first:** Before querying any table, run `\d <table>` to confirm column names. Common mistakes:
- `production_alerts`: uses `pipeline_name` NOT `pipeline`, `threshold_value` NOT `target`, `current_value` NOT `value`, `triggered_at` NOT `fired_at`, `acknowledged`/`resolved` are booleans (not `status` string)
- `production_hourly`: uses `pipeline_name`, `metric_name`, `metric_value`, `hour_bucket`, `recorded_at`, `target_value`
- `production_targets`: uses `target_hourly`/`target_daily` NOT `target_value`
- `successbrian_outbox`: uses `message_text` NOT `message`, no `delivered_at` column
- `scraper_heartbeats`: scraper-level health (not agent-level)
- **`dealsdesk_simple_*` tables**: use `updated_at` NOT `created_at` (e.g., `dealsdesk_simple_inventory`, `dealsdesk_simple_builds`)
- **`successbrian_outbox` agent names**: use hyphenated form (e.g., `meghan-alpha`, NOT `meghan`) — queries for `agent='meghan'` return zero results; the actual agent key is `meghan-alpha`

See `references/ecosystem-central-schema.md` for full column listings of all production tables.

### Cross-schema table discovery — always verify before querying (Sep 18 2026)
**Tables can live in non-`public` schemas unexpectedly.** When a query returns "relation does not exist", the table may exist in a different schema within the same database. Always discover first:
```sql
-- Find which schema a table lives in (critical for ecosystem_central)
SELECT table_schema, table_name FROM information_schema.tables WHERE table_name = 'outbox';
-- Result: successbrian_os | outbox (NOT successbrian.outbox, NOT public.outbox)
```
**Pitfall (Sep 18):** `ecosystem_central` houses tables across schemas `successbrian_os`, `altair`, `public`, and others. `successbrian_os.outbox` has different column names than expected:
- `source_agent` (NOT `agent`) — queries for `agent='dealsdesk'` or `agent='meghan'` return zero
- `message_text` referenced as `body` in some contexts — always check with `\d` or `information_schema.columns`
- `delivered_at` column exists for delivery tracking
- No `telegram_message_id` column — delivery is tracked via `delivered_at` IS NOT NULL

**Agent name format in `successbrian_os.outbox`:** Use hyphenated form (`meghan-alpha`, NOT `meghan`). See schema doc for full mapping.

### Schema DDL requires table ownership, not just DML grants (Sep 14 2026)
ALTER TABLE, CREATE TABLE with FKs, and DROP CONSTRAINT require table ownership. DML grants (`arwdDxt` = INSERT/SELECT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER) are NOT enough. In `ecosystem_central`, `initiatives`, `projects`, `tasks` are owned by `postgres`; `successbrian`/`memory_writer` hold DML grants only. ALTER TABLE ADD COLUMN fails with `must be owner of table X` even though SELECT/INSERT work fine. Fix: run DDL as table owner or superuser: `sudo -n -u postgres psql -d ecosystem_central -f /tmp/ddl.sql`. Pre-check: `SELECT tableowner FROM pg_tables WHERE tablename='X'`. Applies to ALL schema migrations.

### PostgreSQL ADD CONSTRAINT IF NOT EXISTS not supported
PostgreSQL versions before 15 do not support `ADD CONSTRAINT IF NOT EXISTS`. Use plain `ADD CONSTRAINT` and handle at application level. Constraint naming: use consistent prefixes per table (e.g., `tablename_fktype`).

### Migration INSERT blocked by CHECK constraint — modify constraint first
When migrating data into a table with CHECK constraints (e.g., `sbostasks_source_entity_type_check` restricting to specific enum values), the INSERT will fail if your new values aren't in the allowed list. **Always inspect target table constraints before writing INSERT migration SQL:**
```sql
SELECT conname, pg_get_constraintdef(oid) FROM pg_constraint WHERE conrelid = 'tablename'::regclass AND contype = 'c';
```
If values are missing, DROP and re-add the constraint inside the same transaction:
```sql
ALTER TABLE public.sbostasks DROP CONSTRAINT IF EXISTS sbostasks_source_entity_type_check;
ALTER TABLE public.sbostasks ADD CONSTRAINT sbostasks_source_entity_type_check
    CHECK (source_entity_type = ANY (ARRAY['goal', 'project', 'initiative', 'cron', 'n8n', 'manual', 'agent', 'todo']));
```
This was encountered during the Phase 2 `public.brian_todo → sbostasks` migration (340 rows): `source_entity_type='todo'` was not in the original allowed set.

### Schema changes can cross schemas silently
When a table returns "relation does not exist", check `SELECT table_schema FROM information_schema.tables WHERE table_name = 'X'` across all schemas. Tables can live in non-`public` schemas unexpectedly.

### SQL Migration Verification — Always verify before executing
When writing `INSERT ... SELECT` migration SQL between tables, run a 3-step verification before the actual execution. This catches missing columns, invalid type casts, unmapped values, and constraint conflicts early.

**Step 1 — Verify source and target columns exist:**
```python
import psycopg2
conn = psycopg2.connect(host="localhost", user="postgres", dbname="ecosystem_central")
cur = conn.cursor()
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='tasks' AND table_schema='public'")
src_cols = {r[0] for r in cur.fetchall()}
cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name='sbostasks' AND table_schema='public'")
tgt_cols = {r[0] for r in cur.fetchall()}
missing = [c for c in INSERT_COLUMNS if c not in src_cols]
assert not missing, f"Missing source columns: {missing}"
```

**Step 2 — Test CASE expression mappings against real distinct values:**
```python
for col, mapping_func in mappings.items():
    cur.execute(f"SELECT DISTINCT {col} FROM source_table")
    for val in [r[0] for r in cur.fetchall()]:
        result = mapping_func(val)
        assert result is not None, f"Unmapped {col} value: {val!r}"
```

**Step 3 — Dry-run the full SQL in a rolled-back transaction:**
```python
# Replace COMMIT with ROLLBACK, execute, then rollback
dry_run_sql = sql_file_content.replace("COMMIT;", "ROLLBACK;")
cur.execute("BEGIN;")
cur.execute(dry_run_sql)
cur.execute("ROLLBACK;")  # No data changes
```

See `references/migration-verification-pattern.md` for a ready-to-use verification script.

**Common findings during verification (Sep 2026, `public.tasks → sbostasks` migration):**
- Source column may not exist in source table (e.g., `progress_pct` not in `public.tasks`) → use default value in INSERT
- Source column type may differ from target (e.g., TEXT priority → INTEGER, integer[] → bigint[]) → add CASE mapping or explicit cast
- CHECK constraint on target may exclude new values → DROP and re-add constraint in same transaction, preserving existing values
- Source data may have values not anticipated from schema docs → query actual DISTINCT values before finalizing

## Cross-Node Access
AnythingLLM runs ONLY on K11-Alpha (`100.118.53.47:3001`). Node-Zero agents must use the Tailscale IP, NOT localhost.

## Database Location — CRITICAL: Two "ecosystem_central" databases

**SQLite file** (`/home/successbrian/ecosystem_central.db`):
- Contains ONLY huddle tables: `huddle_sessions`, `huddle_messages`, `huddle_agreements`, `huddle_tasks`, `huddle_vps`, `sqlite_sequence`
- NO altair.* tables here
- Query: `sqlite3 /home/successbrian/ecosystem_central.db "SELECT ..."`

**PostgreSQL** (`ecosystem_central` database, host 127.0.0.1:5432):
- Contains ALL `altair.*` tables: `second_brain`, `agent_dreams`, `knowledge_bridge`, `agent_needs`, `recheck_registry`, `brian_decisions`, `issues`, etc.
- Also contains `public.initiatives`, `public.goals` (SBOS hierarchy)
- Query: `psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "SELECT ..."`

**Pitfall:** When writing to `altair.second_brain`, `altair.agent_dreams`, or `altair.knowledge_bridge`, use `psql` or a subprocess call — NOT `sqlite3.connect()`. Writing to the SQLite file will fail with "no such table: altair.second_brain".

**Pitfall:** PostgreSQL array columns (like `tags` in `second_brain`) require `{tag1,tag2}` format in SQL, NOT comma-separated strings like `"tag1,tag2"`.

### 2026-10-03: Critical write-back pitfalls (agents user, column names, NOT NULL)
When writing to ecosystem_central tables from `agents` user:
1. **Permission pitfall:** `agents` DB user has ZERO INSERT permissions on `second_brain`, `knowledge_bridge`, `agent_dreams`, `decision_registry`. All writes must use `psql 'dbname=ecosystem_central user=successbrian host=/var/run/postgresql'`. Silent failure symptom: "null value in column X violates not-null constraint" instead of "permission denied" — wastes time.
2. **Column names by table (verify with `\\d` before writing):**
   - `altair.second_brain`: columns are `topic, category, content, confidence, source, verification, confirmed_at, expires_at, session_id, tags, created_at, updated_at`. **`expires_at` is NOT NULL — always provide a value.** `confidence` is TEXT ('high'/'medium'/'low'), NOT a number. `topic` (NOT `title`). **NOT `public.second_brain`** (different table).
   - `altair.knowledge_bridge`: columns are `id(bigint), sender(text), target(text), subject(text), body(text), urgency(text), created_at(timestamp), read_at(timestamp)`. Urgency values: `routine`, `important`, `critical` (check constraint). Target is broadcast target like `'all'` or agent name. **NOT `public.knowledge_bridge`** (different table with columns `source_agent, target_agent, message, urgency, created_at, read_at, read_count, last_read_by`). **Always verify with `\\d altair.knowledge_bridge` before writing INSERT SQL.**
   - `altair.agent_dreams`: columns are `agent_name, dream_type, summary, details, metrics, created_at`. `summary` (NOT `title`), `details` (NOT `description`). **NOT `public.agent_dreams`** (different table with different schema).
   - `public.decision_registry`: columns are `decision_id, category, decision, status, locked_by, source_agents, source, supersedes, created_at, updated_at, confidence`. Status values are constrained: `brian-locked`, `agent-consensus`, `agent-proposed`, `need-brian-confirm`, `superseded`. **NOT `altair.decision_registry`**.
3. **Always verify schema before writing INSERT/UPDATE SQL.** Never trust column names from memory or from other agents. Run `psql 'dbname=ecosystem_central user=successbrian host=/var/run/postgresql' -c '\d <schema>.<table>'` first.

**Pitfall:** `confirmed_at` column in `second_brain` is NOT NULL — always provide a timestamp in INSERT statements.

**Verification:** Run `python3 scripts/verify-auto-huddle.py` after any `auto_huddle.py` execution to verify all artifacts (10/10 ad-hoc checks).
