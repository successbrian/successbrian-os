---
name: database-consolidation
description: Migrate data from an old PostgreSQL database into people_unified by matching records, deleting originals, and rewiring live scripts via mass sed + compatible schemas — includes full-server pre-migration inventory, name-regex filtering, tracking-table resume, permission fallback, and post-rewire verification
version: 1.1.0
platforms: [linux]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Database Consolidation

Class-level skill for consolidating multiple databases into `people_unified`. Covers migrating tables by cross-DB name matching, tracking-table resume, batch DELETE-after-migrate with permission fallback, mass sed rewiring of live scripts, permission grants for new DB, and post-rewrite verification.

## Triggers

- User has an old database (e.g. `ecosystem_central`) with data that should live in `people_unified`
- Live scripts write to the wrong database
- Pipeline staging tables need periodic draining into main tables
- User wants old database retired and removed
- Quick database retirement — data already migrated, just confirm and drop

## Quick Drop Pattern (Aug 2026)

When a database has been superseded and most data already lives in the canonical database:

1. **Compare row counts** — `SELECT COUNT(*)` on key tables in both databases
2. **Check schema differences** — if schemas don't match, the data already diverged; the old DB is stale
3. **Check last writes** — `SELECT MAX(created_at)` on active tables. If days/weeks old, it's dead
4. **Check active connections** — `SELECT numbackends FROM pg_stat_database`. If idle, safe
5. **Kill lingering sessions** — `SELECT pg_terminate_backend(pid)` for any that remain
6. **Drop** — `DROP DATABASE old_db;`

**Example (leads_db, Aug 2026):** 
- `agent_dreams`: 9 rows in leads_db vs 332 in ecosystem_central (canonical)
- `knowledge_bridge`: 9 rows vs 5,246 (canonical)
- Schemas don't match (leads_db had `dream_date`/`dream_time` columns; ecosystem_central had `dream_type`/`summary`)
- Last write: Aug 10 8:40am (1 row today, 98% stale)
- 2 idle connections → killed → database dropped
- **No migration needed** — the canonical DB already has everything.

## Step 0 — Full Server Inventory (Pre-Migration Audit)

Before touching any data, know the full landscape. Run this as a **single two-query pass**:

### All Databases with Sizes

```sql
SELECT datname, pg_size_pretty(pg_database_size(datname)) as size
FROM pg_database
WHERE datistemplate = false
ORDER BY pg_database_size(datname) DESC;
```

**Tip:** If this query hangs, omit `pg_database_size()` for individual databases and use `psql \l+` instead. The function can be slow under write load.

### All Tables Across Every Database

Use a shell loop or Python to iterate databases, then query `pg_tables` per database:

```python
for db in database_list:
    r = query(f"SELECT schemaname, tablename FROM pg_tables
               WHERE schemaname NOT IN ('pg_catalog','information_schema')
               ORDER BY schemaname, tablename;")
    # Group by schema for human-readable output
    schemas = {}
    for line in result.split('\n'):
        if '|' in line:
            s, t = line.split('|', 1)
            schemas.setdefault(s, []).append(t)
```

This reveals:
- Which databases are active vs abandoned
- Which schemas/tables exist per database (critical for staging-table creation)
- Which databases are too large to query directly (timeout = use `reltuples` estimate)

### Common Findings (Jun 2026 Production)

| Discovery | Action |
|-----------|--------|
| `lead_scraper` is a **database**, not just a schema | Check both the schema in ecosystem_central AND the separate database |
| `leads_db` has 90 tables with Gamma-era data | May need its own consolidation pass |
| `public` schema with dozens of stale tables | Likely droppable — check if any active scripts reference them |
| `infrastructure` schema is locked to non-superusers | Skip — owned by another system user |

**See `references/server-inventory.md` for the full output format and access pitfall table.

## Quick Migration Script

For simple snapshot table migrations, use the bundled `scripts/bulk_migrate_people.py`:

```bash
python3 skills/database-consolidation/scripts/bulk_migrate_people.py people_clean 5000
```

## Step 1 — Inventory the Old Database

List all tables, sizes, and row counts:

```sql
SELECT schemaname || '.' || tablename,
       pg_size_pretty(pg_total_relation_id(schemaname||'.'||tablename)),
       (SELECT reltuples::bigint FROM pg_class WHERE oid = (schemaname||'.'||tablename)::regclass)
FROM pg_tables
WHERE schemaname NOT IN ('pg_catalog', 'information_schema')
ORDER BY schemaname, tablename;
```

Identify what's worth migrating:

| Worth Migrating | Probably Not Worth It |
|---|---|
| Pipeline leads with person names + emails/phones | Archived/raw tables with no enrichment |
| Intel observations with LinkedIn URLs | Business names / role descriptions |
| Enrichment data (MSV, social lookups) | Raw scrape results with no person match |
| Inbox items pending enrichment | Infrastructure/config tables |

## Step 2 — Check for Blocking Foreign Keys

Before DELETE, check FK constraints:

```sql
SELECT con.conname, con.conrelid::regclass
FROM pg_constraint con
WHERE con.confrelid = 'schema.table'::regclass;
```

**Pattern:** Delete child rows first, then delete from parent:

```sql
DELETE FROM child_table WHERE parent_id IN (SELECT id FROM parent_table WHERE condition);
DELETE FROM parent_table WHERE condition;
```

## Step 3 — Choose Resume Strategy: Cursor File vs Tracking Table

There are two approaches for resuming after a crash.

### Approach A: Cursor File (Simple, Fragile)

A file at `/tmp/migration_cursor.txt` saves the last processed ID:

```python
CP_FILE = "/tmp/migration_cursor.txt"
def get_cursor():
    if os.path.exists(CP_FILE):
        with open(CP_FILE) as f: return int(f.read().strip())
    return START_ID

def save_cursor(cursor_id):
    with open(CP_FILE, 'w') as f: f.write(str(cursor_id))
```

**Downsides discovered in production (Jun 2026):**
- Cursor files get **lost on reboot** or cleanup
- No way to distinguish "migrated" from "skipped" (name didn't match, no person found)
- Can't query progress — have to check the log file

### Approach B: Tracking Table (Robust, Queryable) — PREFERRED

Create a tracking table in the **target** database:

```sql
CREATE TABLE IF NOT EXISTS people.migration_tracking (
    old_id INTEGER PRIMARY KEY,
    old_name TEXT NOT NULL,
    matched_person_id INTEGER NOT NULL DEFAULT 0,
    migrated_at TIMESTAMPTZ DEFAULT NOW(),
    has_email BOOLEAN DEFAULT FALSE,
    has_phone BOOLEAN DEFAULT FALSE
);
```

The migration then:
1. Fetches candidates from old DB
2. Processes each
3. INSERTs into tracking table (ON CONFLICT DO NOTHING for safety)

This handles crashes cleanly — re-running just skips already-tracked records.

**Resume with OFFSET:** When using a tracking table, the candidate query needs to skip past already-tracked records to avoid re-fetching the same IDs every batch. Fetch the count first:

```python
tracked_count = sql_new("SELECT COUNT(*) FROM people.migration_tracking")
candidates_raw = sql_old(f"""
    SELECT o.id, o.full_name
    FROM old_schema.oliabo_leads o
    WHERE condition
    ORDER BY o.id
    OFFSET {tracked_count}
    LIMIT 500
""")
```

Then filter against the tracking table in Python (not in SQL — see pitfall below).

### Core Processing Pattern

```python
BATCH_SIZE = 100
SLEEP_BETWEEN = 3
delete_ids = []

for line in batch:
    old_id, name = extract(line)
    person_id = find_person_in_new_db(name)
    if not person_id:
        mark_skipped(old_id, name)
        continue
    insert_email(person_id, email)
    insert_phone(person_id, phone)
    delete_ids.append(old_id)
    mark_migrated(old_id, name, person_id, has_email, has_phone)

# Batch delete at end — much faster than one-at-a-time
if delete_ids:
    ids_str = ",".join(delete_ids)
    execute(f"DELETE FROM old_table WHERE id IN ({ids_str})")
```

### The OFFSET‑Filter Pattern (Recovery‑Safe Batching)

When using a tracking table, the naive approach of `ORDER BY id LIMIT 100` keeps re‑fetching the same already‑tracked records every batch. Fix with a two‑stage fetch:

```python
# Stage 1 — fetch candidates from old DB, skipping past known tracked count
tracked_count = int(sql_new("SELECT COUNT(*) FROM people.migration_tracking"))
candidates_raw = sql_old(f"""
    SELECT id, full_name FROM old_table
    WHERE status = 'enriched'
    ORDER BY id
    OFFSET {tracked_count}
    LIMIT 500                    # 5× BATCH_SIZE to allow for skips
""")

# Stage 2 — build in‑memory filter set from tracking table
already_done = set()
for row in sql_new("SELECT old_id::text FROM people.migration_tracking").split("\\n"):
    if row.strip().isdigit():
        already_done.add(int(row.strip()))

# Stage 3 — pick BATCH_SIZE records that are actually new
rows = []
for line in candidates_raw.split("\\n"):
    parts = line.split("\\t")
    if len(parts) >= 2 and parts[0].isdigit() and int(parts[0]) not in already_done:
        rows.append((int(parts[0]), parts[1]))
        if len(rows) >= BATCH_SIZE:
            break

if not rows:
    return 0  # nothing new to do
```

**Why two stages instead of a single SQL query?** PostgreSQL cannot reference a different database inside a subquery. `SELECT ... FROM old_db WHERE NOT EXISTS (SELECT 1 FROM new_db.tracking ...)` fails silently — the subquery always returns empty. See pitfalls below.

This pattern makes the migration **trivially restartable** — kill it, fix a bug, re‑run. Every restart skips already‑tracked records. No cursor file to lose, no "is it done?" guesswork.

### Multi-Line Text Breaks Pipe-Delimited Parsing — Use JSON Aggregation

**Pitfall discovered Aug 2026:** The common `pg_rows()` pattern using `psql -A -F '|'` (pipe-delimited, no alignment) breaks when text fields contain embedded newlines. The `\n` in a multi-line `pros`, `cons`, or `discussion` field causes psql to output actual newlines, splitting one logical row across multiple output lines. The line-by-line parser then sees mismatched column counts and silently drops rows.

**Symptoms:** `pg_rows()` returns fewer rows than expected, or empty results, even though `psql` direct queries show the data. The first data row is often missing because it gets split across lines and the parser can't reassemble.

**Fix — use JSON aggregation instead:**
```python
def pg_rows(query):
    """Run query, return list of dicts. Uses row_to_json to handle multi-line text."""
    json_query = f"""
        SELECT json_agg(row_to_json(t)) FROM ({query}) t
    """
    raw = pg(json_query)  # pg() uses -t -A for single-value output
    if not raw:
        return []
    import json
    try:
        result = json.loads(raw)
        return result if result else []
    except json.JSONDecodeError:
        return []
```

**Why this works:** PostgreSQL's `row_to_json()` properly escapes newlines as `\n` within JSON strings. The JSON parser correctly reconstructs multi-line fields. No more silent row drops.

**When to use each approach:**
- **Pipe-delimited** (`-A -F '|'`): Simple queries with no text/notes fields. Fast, no JSON overhead.
- **JSON aggregation** (`json_agg(row_to_json(t))`): Any query that may return multi-line text fields (discussion threads, notes, pros/cons, error messages). Slightly more overhead but handles newlines correctly.

### Missing Source Column on `people.phones` — Silent Fail

**Critical pitfall discovered Jun 15, 2026:** `people.emails` has a `source` column but `people.phones` does NOT. The migration script's `insert_phone()` function was written to INSERT with a `VALUES (pid, phone, 'source_tag')` pattern matching `insert_email()`. These INSERTs silently fail — psql returns exit code 0 but the error message (column does not exist) is on stderr, which most migration scripts don't check.

**Result:** All ~2,117 phone INSERTS from pipeline_leads and altair_inbox failed silently. The tracking table's `has_phone=true` flag was set, but no actual phone records were created.

**Detection:** A `SELECT source, COUNT(*) FROM people.phones GROUP BY source` query returns no rows — because the column literally doesn't exist. The query succeeds (people.phones exists) but the `source` reference in the WHERE clause errors out. Symptoms:
- `GROUP BY source` → "column source does not exist"
- `WHERE source = 'pipeline_leads'` → "column source does not exist"
- The `COUNT(*) FROM people.emails WHERE source='pipeline_leads'` query works fine on emails

**Fix BEFORE running any phone migration:**
```sql
ALTER TABLE people.phones ADD COLUMN IF NOT EXISTS source TEXT;
CREATE INDEX IF NOT EXISTS idx_phones_source ON people.phones(source);
```

The ALTER TABLE may time out if the phones table is large (2.6M rows in production). Increase timeout or retry.

**Post-fix recovery:** The old DB's records with phones were already deleted (DELETE ran successfully after the permission fix). Phone numbers from the first pass are lost. However, check if they already exist in the DB via other sources (msv_bridge, msv_migration, etc.) — `ON CONFLICT DO NOTHING` on the `(person_id, phone)` UNIQUE constraint would have silently caught duplicates. In production, only ~5 of 1,991 pipeline_leads phones were genuinely new — the rest existed from other enrichments.

**Design lesson:** Always verify every INSERT target table's schema matches the INSERT column list before running a migration. `emails` has source; `phones` doesn't. Never assume structural symmetry between tables in the same schema.

### Output Buffering (Python)

When the migration script runs as a background process (not connected to a TTY), Python buffers stdout. This causes the background terminal to show zero output for minutes, then suddenly dump it all at the end — or never show it if the process dies.

**Fix every log line:**
```python
def log(msg):
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)
```

**And run with:**
```bash
python3 -u migrate_all.py   # -u disables stdio buffering entirely
```

### Large Table Migration Timeouts

**Pitfall (Jun 2026):** Inserting 1.1M+ rows into `people.people` via `INSERT ... ON CONFLICT DO NOTHING` times out after 120s in execute_code. The `people.people` table has no unique constraint on `primary_email` (only an index), so ON CONFLICT fails silently or times out on large batches.

**Workaround:**
1. **Export to TSV first** (fast, no timeout): `psql -c "\\COPY ... TO '/tmp/table.tsv'"`
2. **Use server-side COPY + temp table pattern** for large migrations
3. **Batch in SQL chunks** of 10K rows with explicit COMMIT
4. **Or use direct psql sessions** outside execute_code for large operations

**Check for unique constraints BEFORE migration:**
```sql
-- This will show if primary_email has a unique constraint
SELECT conname, pg_get_constraintdef(oid) 
FROM pg_constraint 
WHERE conrelid = 'people.people'::regclass AND contype = 'u';
```

If no unique constraint exists, `ON CONFLICT primary_email DO NOTHING` will fail. Use `WHERE NOT EXISTS` subquery instead for deduplication.

### ON CONFLICT Requires Unique Constraint

**Pitfall discovered:** `ON CONFLICT DO NOTHING` on `people.people` with `primary_email` fails because `idx_people_primary_email` is an index, NOT a unique constraint. The correct syntax requires the constraint name:

```sql
-- FAILS - no unique constraint on primary_email
INSERT INTO people.people (..., primary_email, ...) VALUES (...) ON CONFLICT (primary_email) DO NOTHING;

-- WORKS - use WHERE NOT EXISTS for deduplication
INSERT INTO people.people (...) 
SELECT ... FROM source_table 
WHERE primary_email NOT IN (SELECT primary_email FROM people.people WHERE primary_email IS NOT NULL);
```

Or create a proper unique constraint before migration:
```sql
ALTER TABLE people.people ADD CONSTRAINT unique_primary_email UNIQUE (primary_email);
-- Note: May timeout on large tables (2.6M+ rows) - use CREATE INDEX CONCURRENTLY instead
```

### Critical — DELETE, Not Archive

**User preference (Brian, Jun 13 2026):** After data is successfully migrated to `people_unified`, DELETE the source record. Do NOT UPDATE status='archived' or add migration notes. The user explicitly corrected this pattern. No rollback. The data lives in `people_unified` now.

### Name Matching

Both databases use different ID schemes (UUID in old, serial integer in new). Match by name:

```python
# Clean the name first
name = re.sub(r'\s+', ' ', full_name.strip())
name = re.sub(r'[^\w\s\'-]', '', name)
parts = name.split()
fn, ln = parts[0], parts[-1]  # first word = first name, last word = last name

# Query new DB
match = sql_new(f"SELECT id FROM people.people WHERE first_name = '{fn_e}' AND last_name = '{ln_e}' LIMIT 1")
```

**⚠️ Name-only matching collapses same-named people into ONE record (mass lumping).** This `LIMIT 1` on first+last name is the exact bug that produced a 21× collapse: 1.1M address rows held ~824K distinct real people (by name+city+state) but were attached to only 38,827 `person_id`s — every "Amy Roy"/"Soo Kim" nationwide merged into one person (avg ~77 addresses each). Worst sources: `fec_donor`, `frazer_cms_funeral`, `tracey_biller:hot_list`, `msv-relative:<name>`. **Fix:** key identity on `LOWER(name) + city + state` (+ zip when present), never name alone. The addresses themselves are intact — only the person link is wrong — so re-link (split by name+city+state), don't re-scrape, except to recover identity fields (employer/occupation) that lumping destroyed. See `references/name-only-lumping-and-fec-rescrape-2026-09-09.md`.

**Regex filter for person names** (filters out businesses, roles, descriptions):

**Strict** (catches only "FirstName LastName"):
```
^[A-Z][a-z]{2,} [A-Z][a-z]{2,}$
```

**Lenient** (catches middle initials like "Brooke M Pai", hyphenated names, apostrophes):
```
^[A-Z][a-zA-Z'-]* [A-Z][a-zA-Z'-]+( [A-Z][a-zA-Z'.-]*)*$
```

Choose strict when you want zero false positives at the cost of missing ~20% of valid names. Choose lenient when you want maximum coverage — the name matching step will still filter non-people by failing to find a matching person_id.

**Important:** Always use `parts[0]` for first_name and `parts[-1]` for last_name, even with middle names. The middle initials are ignored for matching purposes — they only help pass the regex filter.

**Business name contamination in enriched data:** The old DB's `full_name` field is full of non-person entries — business names ("Club Pilates Wayzata"), page titles ("Event: Sound Bath"), role descriptions ("Staff", "Operator I"), and search result headers ("Hospitals/Lincoln - NYC Health"). These pass lenient regex checks but won't match any person in `people.people`. In production (Jun 2026), ~121K of 210K enriched records were garbage like this — the real filter is the name match against `people.people`, not the regex. Don't waste time designing a perfect regex; accept that 40‑60% of enriched records will be skipped and that's normal.

### Permission Fallback for DELETE

**Critical pitfall discovered Jun 2026:** The `memory_writer` user (TCP access via password) has SELECT/INSERT but NOT DELETE on most `ecosystem_central` tables. The DELETE subprocess call returns exit code 0 (success) even when PostgreSQL writes "permission denied for table leads" to stderr. **You must check stderr, not just the exit code.**

Fix with a two-tier fallback — try memory_writer first, retry with postgres superuser on permission denied:

```python
def sql_old_exec(query, timeout=60):
    cmd = ["psql","-h","127.0.0.1","-U","memory_writer",
           "-d","ecosystem_central","-c", query]
    env = {**os.environ, "PGPASSWORD": "Mem0ry_Wr1t3!2026"}
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
    if r.returncode == 0:
        return True
    if "permission denied" in (r.stderr or "").lower():
        cmd2 = ["sudo","-u","postgres","psql","-d","ecosystem_central","-c", query]
        r2 = subprocess.run(cmd2, capture_output=True, text=True, timeout=timeout)
        return r2.returncode == 0
    return False
```

**Tables owned by postgres that memory_writer cannot DELETE from:** pipeline.leads, pipeline.altair_inbox, lead_scraper.oliabo_leads.

**Verification:** Always re-count after DELETE. Exit code 0 only means psql ran, not that rows were removed.

### Tracking Table Counts ≠ Actual Data Counts (ON CONFLICT DO NOTHING)

The tracking table records every matched person, but `ON CONFLICT DO NOTHING` silently skips inserts where data already exists. Expect a gap:

```
migration_pipeline count: 2,679 (all has_email=true)
people.emails source='pipeline_leads': 1,103
```

This is normal — 1,576 of those emails already existed from other sources. The `has_email` / `has_phone` booleans track whether the old record HAD that data, not whether the INSERT succeeded.

### Clean Names Without Matching People — Create New Person Records

**User preference (Brian, Jun 15 2026):** "names are worth inserting." When a clean person name has no matching record in `people.people`, create a new person record rather than skipping the name entirely.

Previously, the migration only inserted data (emails/phones) when a person was found; unmatched names were skipped. The corrected pattern:

```python
pid = find_person(fn, ln)
if not pid:
    # Create new person record with name + location data
    result = exec(f"INSERT INTO people.people (first_name, last_name, city, state, occupation, company) VALUES (...) RETURNING id")
    pid = result
    # Then insert any email/phone as normal
    if email: insert_email(pid, email)
    if phone: insert_phone(pid, phone)
```

**Filter what's worth inserting:** Not every name that passes the regex is a real person. Check for real-person indicators:
- Name has an associated email address → usually a real person
- Name is a title/role rather than a person → skip (e.g., "Territory Sales Representative")
- Business names with common prefix patterns → skip (e.g., "Club", "Life", "The", "Our")

Implement a business-name prefix blacklist for safety:
```python
biz_prefixes = ['Club ', 'Life ', 'The ', 'Our ', 'Wellness ', 'Edina ', 'Visit ', 'Paragon ', 'Southdale ']
```

### Dossier Extraction (JSONB → Flat Tables)

Old DBs (especially Gamma-era) often store enrichment data as JSONB arrays in tables like `lead_scraper.lead_dossiers`. These contain emails/phones/holehe results/maigret profiles in JSON format that need extraction.

### ⚠️ Sequencing Hazard — Extract Before You Drop

The extraction script reads from a live source table. If you drop the source schema (e.g., `DROP SCHEMA lead_scraper CASCADE`) while extraction is still running in a background process, PostgreSQL kills the worker's connection — the subprocess exits with code -1 (killed/signaled). The script **may have saved partial data** (because it inserts immediately with `ON CONFLICT DO NOTHING`), but the completion marker won't be written and you won't know if everything was processed.

**Correct ordering:**

1. Start extraction
2. Wait for the completion log message or tracking-table marker
3. Verify tracked count ≈ total in source
4. Only then drop the source schema

**Production example (Jun 15, 2026):** The `extract_dossiers.py` script was still processing 4,745 dossiers when `DROP SCHEMA lead_scraper CASCADE` ran in the foreground. The script logged "Found 4745 dossiers with data" then immediately died (exit -1). Partial recovery: **26 people matched, 2,280 new emails, 7,546 new phones** survived because each INSERT was committed individually. The remaining dossiers were lost. `people.migration_dossiers` was empty — the completion line never executed.

**Partial recovery is automatic** for whatever was already inserted (ON CONFLICT DO NOTHING). But some records will always be missed. Accept the data loss or restore from a pre-drop backup. The safest approach: run extraction as a foreground task with a generous timeout, not as a background process, when you know a destructive operation is imminent.

**Pattern:** Export to TSV → process in Python → batch INSERT:

```python
# Step 1: Export from old DB to TSV (use sudo -u postgres for permission)
sudo -u postgres psql -d old_db -c "\\COPY (SELECT full_name, emails::text, phones::text FROM lead_scraper.lead_dossiers WHERE emails != '[]'::jsonb) TO '/tmp/dossiers.tsv' DELIMITER E'\\t'"

# Step 2: Read TSV, extract emails/phones from JSONB
with open('/tmp/dossiers.tsv') as f:
    for line in f:
        parts = line.split('\\t')
        emails = json.loads(parts[1])   # JSON array of strings
        phones = json.loads(parts[2])

# Step 3: Match names to people in new DB
pid = find_person(fn, ln)  # Expect ~1% match rate

# Step 4: Batch INSERT with ON CONFLICT DO NOTHING — 500x faster than per-row
batch = ','.join([f"({pid}, '{email}', 'dossier')" for email in emails])
exec(f"INSERT INTO people.emails (person_id, email, source) VALUES {batch} ON CONFLICT DO NOTHING")
```

**Batching for speed:** Build a list of value tuples in Python, then INSERT in groups of 500.

**YMMV on match rate:** In production (Jun 2026), only 50 of 4,867 dossiers matched a person in `people.people` (1%). The names come from the old people table (~1.3M records) — most are unique to that system.

### Obituary Pipeline Staging Tables

Some pipeline scripts need intermediate staging tables in the new DB. The obituary pipeline (`obit-miner-v2.py`, `obit-llm-extractor.py`) reads from `lead_scraper.obituary_raw` and writes extracted people to `lead_scraper.oliabo_leads` as staging.

**Fix: Create matching tables in the target DB BEFORE rewiring scripts.**

```sql
CREATE SCHEMA IF NOT EXISTS lead_scraper;
CREATE TABLE IF NOT EXISTS lead_scraper.obituary_raw (
    id SERIAL PRIMARY KEY,
    url TEXT NOT NULL,
    source TEXT,
    raw_html TEXT,
    raw_text TEXT,
    fetched_at TIMESTAMPTZ DEFAULT NOW(),
    processed BOOLEAN DEFAULT FALSE,
    deceased_name TEXT
);
CREATE TABLE IF NOT EXISTS lead_scraper.oliabo_leads (
    id SERIAL PRIMARY KEY,
    full_name TEXT, email TEXT, phone TEXT,
    city TEXT, state TEXT, source TEXT,
    quality_score INTEGER DEFAULT 0,
    status TEXT DEFAULT 'new',
    msv_data JSONB DEFAULT '{}',
    msv_phones JSONB DEFAULT '[]',
    msv_addresses JSONB DEFAULT '[]',
    msv_relatives JSONB DEFAULT '[]',
    social_data JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS idx_oliabo_status ON lead_scraper.oliabo_leads(status);
CREATE INDEX IF NOT EXISTS idx_obit_processed ON lead_scraper.obituary_raw(processed) WHERE processed = FALSE;
```

**Grant permissions** to the script's DB user:
```sql
GRANT ALL PRIVILEGES ON SCHEMA lead_scraper TO memory_writer;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA lead_scraper TO memory_writer;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA lead_scraper TO memory_writer;
```

**Then rewire the script** using `sed -i 's/old_db/new_db/g'`. The script continues to find its staging tables because they now exist in the new database.

**Copy existing data** into the new staging tables:
```bash
# Export (superuser for server-side COPY)
sudo -u postgres psql -d old_db -c "\\COPY (SELECT ... FROM lead_scraper.obituary_raw) TO '/tmp/export.tsv'"

# Import (any user for client-side \\copy)
psql -h /var/run/postgresql -U successbrian -d new_db -c "\\COPY lead_scraper.obituary_raw (...) FROM '/tmp/export.tsv'"
```

**Important:** Server-side `COPY` requires `pg_read_server_files` privilege. Client-side `\\copy` works for any user. Always use `\\copy` when running as non-superuser.

### Post-Migration Garbage Cleanup

After migrating clean person-name records, the old DB still has 60-80% garbage (business names, page titles, roles, search result headers). Clean in a separate superuser batch DELETE:

```bash
sudo -u postgres psql -d ecosystem_central -c "
  DELETE FROM pipeline.leads WHERE name !~ '^[A-Z][a-zA-Z''-]+ [A-Z][a-zA-Z''.-]+( [A-Z][a-zA-Z''.-]+)*$'
     OR (email IS NULL AND (phone IS NULL OR phone = ''));
  DELETE FROM pipeline.altair_inbox WHERE status='pending'
    AND full_name !~ '^[A-Z][a-zA-Z''-]+ [A-Z][a-zA-Z''.-]+( [A-Z][a-zA-Z''.-]*)*$';
"
```

For 1M+ row tables (oliabo_leads), delete in chunks of 10K or accept the old DB will be retired in place.

### Botched Migration Recovery

When a previous migration attempt left ghost records:
- **Cursor file is lost** (reboot, cleanup, etc.)
- **DELETE timed out** so records are still in old DB with original status
- **No tracking table** was created — can't tell what was already migrated
- **Records are duplicated** — already in new DB but still present in old DB

Recovery approach:

1. **Use session_search to find the prior state** — see `references/session-search-recovery.md` for the technique. The session's compaction summary often contains the exact cursor position, PID, and error details you need.

2. **Create a tracking table** in the target DB as described above. Pre‑populate it opportunistically:
   ```sql
   INSERT INTO people.migration_tracking (old_id, old_name, matched_person_id)
   SELECT o.id, o.full_name, p.id
   FROM ecosystem_central.lead_scraper.oliabo_leads o
   JOIN people.people p ON p.first_name = SPLIT_PART(o.full_name, ' ', 1)
     AND p.last_name = SPLIT_PART(o.full_name, ' ', ARRAY_LENGTH(STRING_TO_ARRAY(o.full_name, ' '), 1))
   WHERE o.status = 'enriched'
     AND o.full_name ~ '^[A-Z][a-z]+ [A-Z][a-z]+$'
   ON CONFLICT DO NOTHING;
   ```
   (Only works for simple "FirstName LastName" patterns — other names require running the full migration.)

2. **Run the migration with the OFFSET‑Filter pattern.** Records that were already migrated will be re‑matched and any new emails/phones inserted via `ON CONFLICT DO NOTHING` (harmless). The tracking table captures every attempt.

3. **Accept the cost of redundant INSERT attempts.** With `ON CONFLICT DO NOTHING` on emails, phones, and addresses, replaying 77K already-migrated records adds ~10 minutes of runtime but causes zero data corruption. The alternative (reverse-engineering what was done) is fragile and wastes more time than the replay.

### Batch DELETE Optimization

Do NOT delete one record at a time in a loop — each DELETE is a round-trip. Instead:

```python
# SLOW — 100 round-trips per batch
for old_id in processed_ids:
    sql_old_exec(f"DELETE FROM old_table WHERE id = {old_id}")

# FAST — 1 round-trip per batch
ids_str = ",".join(processed_ids)
sql_old_exec(f"DELETE FROM old_table WHERE id IN ({ids_str})")
```

ON CONFLICT DO NOTHING. This improved throughput from ~350/min to ~1,000/min in production.

**Patched:** The `source` column now exists on `people.phones` (Jun 22, 2026). Existing migrations can use `INSERT INTO people.phones (person_id, phone, source)`.

## Step 4 — Post-Consolidation Audit: What Still Points at Ghost Tables

**Critical step that's easy to skip.** After dropping old schemas and tables, there are almost always scripts that still reference the old database and will fail silently. The user found out when I said "all clean" then immediately pointed at more data — a contradiction that erodes trust.

### Find All References

```bash
grep -rn "old_database_name" /path/to/scripts/ --include="*.py" --include="*.sh" | grep -v ".pyc"
```

### Cross-Reference Against Active Cron Jobs

Not every script that references the old DB is a problem — some are dead migration scripts that already ran. The ones that matter are:

1. **Scheduled cron jobs** — check `hermes cron list` AND `crontab -l`
2. **System crontab entries** — especially scripts like `pipeline-247.sh` that run every 30m/1h
3. **Scripts in active agent profiles** — check `~/.hermes/profiles/*/scripts/`

Cross-reference the grep hits against active jobs:

```bash
grep -rln "old_db" /active/scripts/ > /tmp/stale_scripts.txt
grep -f /tmp/stale_scripts.txt <(crontab -l 2>/dev/null) || echo "None in crontab"
```

### Remove Broken Queries from Orchestrator Scripts

Shell scripts like `pipeline-247.sh` often have a single DB query in a larger orchestrator. The rest (restarting services, launching processes, A2A heartbeats) still works. **Don't delete the whole script — just remove the broken query block.**

```bash
# Verify the script still runs cleanly after removal
bash -n /path/to/script.sh
```

### NEVER Contradict Your Migration Report

When Brian asks "is it done?" and you say yes, then immediately point at more data sources, you lose credibility. **Before declaring "all clean," run one more sweep:**

1. Check if any other databases hold similar staging/enriched data
2. Estimate how much is actionable (real person emails/phones vs corporate junk)
3. If it's mostly junk (e.g., 123 unique emails across 45K rows, most being `info@company.com`), say so upfront
4. Say "people_unified is the only active database; there's a legacy DB with 45K rows of mostly corporate junk, maybe N worth extracting"


## Step 5 — Rewire Live Scripts (Schema-Compatible)

### Cross-Schema Rewiring: When Schemas Differ Between Old and New DB

After consolidation, the source tables often survive in a different database with a compatible schema but missing columns. The `lead_scraper.oliabo_leads` table existed in both `ecosystem_central` (old, ~20 columns) and `people_unified` (new, ~13 columns). Scripts that wrote columns like `source_url`, `social_status`, `discovered_at` into the old table would fail when pointed at the new one.

**⚠️ CRITICAL: DO NOT extend transitional staging tables.**

The first instinct (and what I did in production Jun 15, 2026) is to add the missing columns to the staging table so the old scripts work as-is. **Brian corrected this immediately.** The `lead_scraper.oliabo_leads` table is a Gamma-era staging leftover — it exists in `people_unified` as a bridge for the migration, not as a permanent part of the schema. Adding columns to it entrenches old pipeline patterns instead of breaking them.

**Before adding any column to a staging table, ask:**
1. Is this table core (`people.people`, `people.emails`, `people.phones`, `people.social_profiles`) or transitional (`oliabo_leads`, `obituary_raw`)?
2. If transitional — can the script be rewritten to write directly to core tables instead?
3. Does `people.people` already have purpose-built columns for this? (e.g., `maigret_date`/`maigret_result` for social enrichment, `tags[]` for workflow state, `extra_data` JSONB for arbitrary enrichment)

**Correct approach: Rewrite the script to use core tables.**

```python
# DON'T: extend staging table columns + rewire DB
ALTER TABLE lead_scraper.oliabo_leads ADD COLUMN social_status TEXT;

# DO: rewrite to use purpose-built columns in core tables
# YouTube scraper → INSERT INTO people.people (first_name, source, tags, extra_data)
# Maigret enricher → query people.people WHERE 'pending_maigret' = ANY(tags) AND maigret_date IS NULL
# Maigret results → UPDATE people.people SET maigret_result = ..., maigret_date = NOW(); INSERT INTO people.social_profiles(...)
```

See the "Rewiring Daemon Scripts" subsection below for the full YouTube → Maigret pipeline rewrite pattern.

### Password-to-Socket Connective Rewire

Scripts that previously connected via TCP with password (e.g., `memory_writer@127.0.0.1`) often fail when pointed at the new database because:

- `people_unified` may not have granted permissions to `memory_writer`
- The password mechanism relies on `pg_hba.conf` trust entries
- Unix socket auth (`/var/run/postgresql`) as `successbrian` is cleaner

**The full rewire for each script:**

```python
# OLD
DB = "ecosystem_central"
DB_USER = "memory_writer"
DB_PASS = "somepassword"

def sql(q):
    env = {"PGPASSWORD": DB_PASS}
    return subprocess.run(["psql", "-h", "127.0.0.1", "-U", DB_USER, "-d", DB, ...])

# NEW
DB = "people_unified"
DB_USER = "successbrian"

def sql(q):
    return subprocess.run(["psql", "-h", "/var/run/postgresql", "-U", DB_USER, "-d", DB, ...])
```

**Repeat for every subprocess.run call in the file** — scripts with multiple DB functions (sql(), insert_batch(), etc.) all need the same connection string change.

### Rewiring Daemon Scripts to Core Tables (YouTube → Maigret Pipeline)

Some scripts are 24/7 daemons (infinite loop) that form a multi-step pipeline. The YouTube Comment Scraper → Maigret Enricher pipeline is the canonical example on this ecosystem. The old architecture used `lead_scraper.oliabo_leads` as a staging buffer between them. The correct rewired architecture uses `people.people` directly with purpose-built columns.

#### Old Pipeline (DEAD — uses staging table)

```
YouTube Scraper (youtube_daemon.py)
  │  INSERT INTO lead_scraper.oliabo_leads (city, full_name, source, status='pending_maigret')
  ▼
Maigret Enricher (maigret_enricher.py)
  │  SELECT FROM lead_scraper.oliabo_leads WHERE status='pending_maigret'
  │  UPDATE lead_scraper.oliabo_leads SET status='enriched', social_data=...
  ▼
Pipeline drain cron (every 15 min)
  │  Drain oliabo_leads → people.people
```

#### New Pipeline (LIVE — uses core tables)

```
YouTube Scraper (youtube_daemon.py)
  │  INSERT INTO people.people (first_name=username, source='youtube_<channel>', 
  │      tags=['pending_maigret','youtube_commenter'], extra_data='{"note": "..."}')
  ▼
Maigret Enricher (maigret_enricher.py)
  │  SELECT FROM people.people WHERE 'pending_maigret' = ANY(tags) AND maigret_date IS NULL
  │  UPDATE people.people SET maigret_result=..., maigret_date=NOW(),
  │      tags=array_remove(tags, 'pending_maigret')
  │  INSERT INTO people.social_profiles (person_id, platform, profile_url, username, bio)
```

#### Key Columns on `people.people`

| Column | Type | Purpose |
|--------|------|---------|
| `first_name` | text | Holds YouTube username temporarily until maigret discovers real name |
| `maigret_date` | timestamp | NULL = needs enrichment, set = enriched |
| `maigret_result` | text | JSONB serialized maigret results |
| `tags` | text[] | `'pending_maigret'` signals need for enrichment. Also `'youtube_commenter'`, `'discovered'`, etc. |
| `source` | text | Origin: `'youtube_DoctorMike'`, `'tracey_biller:hawaii'`, etc. |
| `extra_data` | jsonb | Catch-all; store notes, comments, metadata |

#### Maigret Enricher Flow (Rewired)

```python
def fetch_batch():
    rows = sql_rows(f"""
        SELECT id, first_name, source
        FROM people.people
        WHERE 'pending_maigret' = ANY(tags)
          AND maigret_date IS NULL
          AND first_name IS NOT NULL
          AND length(first_name) >= 2
        ORDER BY id ASC
        LIMIT {BATCH_SIZE};
    """)

def update_person(person_id, result):
    if not result:
        sql(f"""
            UPDATE people.people
            SET maigret_result = '{{"maigret": "no_results"}}'::jsonb,
                maigret_date = NOW(),
                tags = array_remove(tags, 'pending_maigret')
            WHERE id = {person_id};
        """)
        return
    
    # Update maigret fields + optionally fix first_name/last_name from discovered real name
    name_update = ""
    if result.get("real_name"):
        parts = result["real_name"].split(None, 1)
        fn = esc(parts[0]); ln = esc(parts[1]) if len(parts) > 1 else ""
        name_update = f", first_name = '{fn}', last_name = '{ln}'" if ln else f", first_name = '{fn}'"
    
    sql(f"""
        UPDATE people.people
        SET maigret_result = '{esc(social_data)}'::jsonb,
            maigret_date = NOW(),
            tags = array_remove(tags, 'pending_maigret'){name_update}
        WHERE id = {person_id};
    """)
    
    # Insert discovered social profiles into their own table
    for platform, info in result["socials"].items():
        sql(f"""
            INSERT INTO people.social_profiles
                (person_id, platform, profile_url, username)
            VALUES ({person_id}, '{esc(platform)}', '{esc(url)}', '{esc(handle)}')
            ON CONFLICT DO NOTHING;
        """)
```

#### YouTube Scraper INSERT (Rewired)

```python
def insert_people(leads):
    for username, ch_name, video_title, comment in leads:
        handle = esc(username.strip("@"))
        source = f"youtube_{esc(ch_name.lower().replace(' ', '_'))}"
        tags = "{\"pending_maigret\",\"youtube_commenter\"}"
        sql(f"""
            INSERT INTO people.people (first_name, source, tags, extra_data)
            VALUES ('{handle}', '{source}', '{tags}'::text[],
                    '{{"note": "{esc(note)}"}}'::jsonb)
            ON CONFLICT DO NOTHING;
        """)
```

#### Advantages of Core-Table Architecture

1. **No staging table drain cron** — maigret enricher picks up directly from `people.people`
2. **No duplicate storage** — data lives in one place from discovery
3. **Purpose-built columns** — `maigret_date`/`maigret_result` exist specifically for this
4. **Discoverable state** — can query `WHERE 'pending_maigret' = ANY(tags)` at any time
5. **No extension trap** — never tempted to add columns to transitional tables

#### Rollback If You Extended a Staging Table

If you already added columns to a staging table and need to undo:

```sql
ALTER TABLE lead_scraper.oliabo_leads 
  DROP COLUMN IF EXISTS source_url,
  DROP COLUMN IF EXISTS social_status,
  DROP COLUMN IF EXISTS discovered_at,
  DROP COLUMN IF EXISTS person_uuid,
  DROP COLUMN IF EXISTS msv_status,
  DROP COLUMN IF EXISTS profile_url,
  DROP COLUMN IF EXISTS last_processed_by;
```

Then rewrite the scripts per the patterns above.

After changing DB references, verify every script:

```bash
# 1. Syntax check
python3 -c "import ast; ast.parse(open('script.py').read()); print('OK')"

# 2. Quick functional test — verify the DB connection works
python3 -c "
import subprocess
r = subprocess.run(['psql', '-h', '/var/run/postgresql', '-U', 'successbrian',
    '-d', 'people_unified', '-t', '-A', '-c', 'SELECT 1;'],
    capture_output=True, text=True, timeout=10)
print(f'Connection: {r.stdout.strip()}')
"

# 3. Check no remaining references to old DB/user
grep -n "old_connect_string\|old_password" script.py | grep -v "^[[:space:]]*#" && echo "STALE REFS FOUND"
```

### The Staging-Table Rewire Pattern (First Pass)

1. **Create compatible tables** in the new database with identical schema names:

```sql
CREATE SCHEMA IF NOT EXISTS pipeline;
CREATE TABLE IF NOT EXISTS pipeline.leads (id SERIAL PRIMARY KEY, name TEXT, ...);
```

2. **Change connection strings** — swap `-d old_db` for `-d new_db`.
3. **Set up auto-drain cron** to periodically drain staging tables into canonical tables.

### ⚠️ The Direct-Write Pattern (User Preference — Corrected)

**Do NOT use the staging-table + auto-drain cron pattern unless explicitly asked.** Brian rejected this approach. The final pattern after correction:

Rewrite the `insert_leads()` function to write directly to `people.people` / `people.emails` / `people.phones` instead of inserting into a `pipeline.leads` staging table:

```python
# Instead of batch INSERT INTO pipeline.leads, do per-lead:
for lead in leads:
    raw_name = lead.get('name', '').strip()
    parts = raw_name.split()
    if len(parts) < 2: continue
    fn = parts[0].replace("'", "''")
    ln = parts[-1].replace("'", "''")
    
    # Find or create person
    exists = pg(f"SELECT id FROM people.people WHERE first_name='{fn}' AND last_name='{ln}' LIMIT 1")
    if exists and exists.isdigit():
        pid = int(exists)
        # Update missing fields
        sets = []
        if city: sets.append(f"city = COALESCE(NULLIF(city,''), '{city}'")
        if sets: pg(f"UPDATE people.people SET {','.join(sets)} WHERE id = {pid}")
    else:
        # New person
        pg(f"INSERT INTO people.people (first_name,last_name,city,state,source) VALUES (...)")

    # Insert email/phone directly
    if email: pg(f"INSERT INTO people.emails (person_id,email,source) VALUES ({pid},'{email}','scout') ON CONFLICT DO NOTHING")
    if phone: pg(f"INSERT INTO people.phones (person_id,phone,source) VALUES ({pid},'{phone}','scout') ON CONFLICT DO NOTHING")
```

**Tradeoff accepted:** Slower per-record (individual SELECT + INSERT vs batch) but eliminates the staging table and cron entirely. Brian prefers clean architecture over batch throughput.

**Exception:** `pipeline.altair_inbox` can still be used for orphan data — emails/phones found without a real person name (e.g., "Edina Lead" placeholders that can't be matched to a person).

### Deprecating Dead Pipeline Bridge Scripts

When a script's only purpose was to bridge data into a now-dead pipeline, the correct action is **not** to rewrite it — it's to mark it obsolete.

**Signal:** The script:
1. Reads from a table in the **new** database (already migrated data)
2. Writes to a **dead** table or schema in the old database
3. The old table/schema served a pipeline that no longer exists

**Example (Jun 15, 2026):** `inject_tracey_msv.py` read phone-only Tracey Biller leads from `people_unified` and wrote them to `ecosystem_central.lead_scraper.people` + `lead_scraper.oliabo_leads`. Both old tables were already dropped. The leads were already in `people.people`. The script's only purpose was to feed the old MSV pipeline, which was dead. The correct fix:

```python
#!/usr/bin/env python3
"""OBSOLETE — leads already live in people_unified."""
import sys
print("OBSOLETE: Tracey Biller leads are already in people.people. No action needed.")
sys.exit(0)
```

**Rule:** If the data is already where it should be and the downstream pipeline is dead, don't rewire — obsolete. Saves the rewrite effort and makes the intention explicit.

### Remote Machine Rewiring (SSH + sed)

When scripts live on a remote machine (like Foxtrot4 at 100.74.113.109) instead of K11-Alpha, the same rewiring (ecosystem_central → people_unified) needs to happen there too. The pattern:

```bash
# 1. Copy the rewritten scripts or sed-in-place
sshpass -p 'password' ssh user@remote "
  for f in /home/user/*.py /home/user/subdir/*.py; do
    sed -i 's/ecosystem_central/people_unified/g' \"\$f\"
  done
"

# 2. Fix connection strings that go through TCP (password auth) instead of Unix socket
# This is the harder part — each script may have a different pattern
# Common fix: change host from 100.118.196.66 (Zero) to /var/run/postgresql (Alpha local)
sed -i 's|-h \"100.118.196.66\" -p \"5432\" -U \"memory_writer\"|-h \"/var/run/postgresql\" -U \"successbrian\"|g' script.py

# 3. For completely different approaches (psql not installed on remote):
# Use psycopg2-based connection instead of subprocess psql
# See ecosystem-librarian → references/remote-task-reporter.md
```

### Check psql Availability

Before diving into rewiring, check if psql is even installed on the remote machine:

```bash
ssh user@remote "which psql" || echo "No psql — scripts use psycopg2 or need different approach"
```

If the remote machine uses Python's psycopg2 library for DB access:
- The DB_NAME change is easy (find+replace the string)
- The host/user change needs attention — the remote connects via Tailscale to K11-Alpha's IP (100.118.53.47), not via Unix socket
- The credential pattern changes: no password needed for Tailscale trust auth

```python
# Before
conn = psycopg2.connect(host="100.118.53.47", port=5432, 
                        dbname="ecosystem_central", user="memory_writer",
                        password="somepass")
# After
conn = psycopg2.connect(host="100.118.53.47", port=5432,
                        dbname="people_unified", user="successbrian")
```

### Post-Tailscale Network Setup

After rewiring scripts, ensure the database accepts the remote connection:

1. **PostgreSQL listen_addresses** — must include the Tailscale IP:
   ```conf
   listen_addresses = 'localhost,100.118.53.47'
   ```
   Then restart: `sudo systemctl restart postgresql`

2. **pg_hba.conf trust entry** — add before reject rules:
   ```
   host people_unified successbrian <remote-tailscale-ip>/32 trust
   ```

3. **Verify from remote:**
   ```bash
   psql -h 100.118.53.47 -U successbrian -d people_unified -c "SELECT 1"
   ```
   If psql isn't on the remote, test via Python:
   ```bash
   python3 -c "import psycopg2; conn = psycopg2.connect(host='100.118.53.47', user='successbrian', dbname='people_unified'); print(conn); conn.close()"
   ```

| Pattern | Old | New |
|---|---|---|
| subprocess psql (successbrian) | `['psql','-U','successbrian','-d','ecosystem_central',...]` | `['psql','-U','successbrian','-d','people_unified',...]` |
| sudo psql (postgres) | `['sudo','-u','postgres','psql','-d','ecosystem_central',...]` | `['sudo','-u','postgres','psql','-d','people_unified',...]` |
| memory_writer TCP (password) | `['psql','-h','127.0.0.1','-U','memory_writer','-d','ecosystem_central',...]` | Change dbname only — `memory_writer` connects without password via 127.0.0.1 (trust auth) |

**Note:** Some scripts have `'password': '***'` as a literal placeholder. The real auth works via `pg_hba.conf` trust/peer — the `***` is never used. Don't be fooled; test the connection bare.

### Mass Rewiring Procedure (44+ Scripts in One Pass)

**Prerequisite — Verify target schema exists before sed:**

Before running `sed -i 's/old_db/new_db/g'`, check that the target database has all the schemas and tables that the scripts reference. Some scripts use schema-qualified table names (e.g., `lead_scraper.obituary_raw`). If `lead_scraper` schema doesn't exist in the target DB, the script will fail after rewiring.

```bash
# 1. Create any missing schemas
psql -h socket -U user -d new_db -c "CREATE SCHEMA IF NOT EXISTS lead_scraper;"
psql -h socket -U user -d new_db -c "CREATE SCHEMA IF NOT EXISTS pipeline;"

# 2. Create any missing staging tables (match old DB schema)
#    Use \d old_schema.table to get the exact column definitions

# 3. Grant permissions for the script's DB user
psql -h socket -U user -d new_db -c "GRANT ALL PRIVILEGES ON SCHEMA lead_scraper TO memory_writer;"
psql -h socket -U user -d new_db -c "GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA lead_scraper TO memory_writer;"
```

**Then proceed with mass sed:**

When you need to change the database name across many scripts at once:

```bash
# Step 1: Find all .py files referencing the old DB name
grep -rn "old_database_name" /path/to/scripts/ --include="*.py" | grep -v ".pyc" | cut -d: -f1 | sort -u

# Step 2: Bulk sed replacement
for f in $(grep -rln "old_database_name" /path/to/scripts/ --include="*.py"); do
    sed -i 's/old_database_name/new_database_name/g' "$f"
done

# Step 3: Verify zero remaining references
grep -rc "old_database_name" /path/to/scripts/ --include="*.py" | grep -v ":0$"
```

**The `sed -i` approach is preferred** over per-file `patch()` when:
- The replacement string is simple (DB name literal, not a code block)
- There are 10+ files to change
- The string appears only in connection strings and DB variable assignments

**Exceptions** — use `patch()` instead when the string appears in comments, documentation, or as part of a larger identifier.

### Post-Rewiring Verification

After changing DB references, verify every connection path:

```bash
# 1. successbrian Unix socket — should work without password
psql -h /var/run/postgresql -U successbrian -d new_database -c "SELECT 1;"

# 2. memory_writer via localhost — may need permission grants
PGPASSWORD=your-password-here psql -h 127.0.0.1 -U memory_writer -d new_db -c "SELECT 1;"

# 3. Write test — verify INSERT permission on key tables
psql -h /var/run/postgresql -U successbrian -d new_db -c "
  BEGIN;
  INSERT INTO pipeline.leads (name, email, source) VALUES ('Test', 't@t.com', 'verify') RETURNING id;
  ROLLBACK;
"
```

### Permission Grants (If Rewired Connections Fail)

After changing `dbname`, some users may lack access to the new database:

```sql
-- Check existing grants
SELECT has_database_privilege('role_name', 'new_db', 'CONNECT');
SELECT has_schema_privilege('role_name', 'pipeline', 'USAGE');
SELECT has_schema_privilege('role_name', 'people', 'USAGE');

-- Grant what's missing
GRANT USAGE ON SCHEMA pipeline TO role_name;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA pipeline TO role_name;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA pipeline TO role_name;
GRANT USAGE ON SCHEMA people TO role_name;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA people TO role_name;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA people TO role_name;
```

### Cross-Database Foreign Key Limitation

**Pitfall (Jun 2026):** PostgreSQL does not support foreign keys across databases. If `pipeline.tasks` in `ecosystem_central` has a FK to `lead_scraper.people_unified(id)`, you cannot recreate this FK pointing to `people_unified.people.people(id)`.

**Correct approach:**
1. **Drop the FK** from the original table (it's invalid for cross-database anyway): `ALTER TABLE table DROP CONSTRAINT fk_name;`
2. **Use application-level validation** in your scripts to check `person_id` exists in `people_unified.people.people` before inserting into `pipeline.tasks`
3. **Or migrate the table** `pipeline.tasks` into `people_unified.people.tasks` where the FK can be valid

Since `pipeline.tasks` is empty during migration, dropping the FK has no immediate impact.

### Migration of Empty Tables

When migrating tables that are already empty (0 rows), you can simply drop them instead of complex data migration:

```sql
-- Check if table has data first
SELECT COUNT(*) FROM pipeline.tasks;  -- 0 rows = safe to drop

-- Drop the table entirely (no data to migrate)
DROP TABLE pipeline.tasks;
```

This is cleaner than maintaining empty staging tables that reference legacy schemas.

### Mass Cleanup of Non-Person Garbage

After migration, the old DB has 60-80% non-person data (business names, page titles, role descriptions). Clean in a single superuser batch DELETE:

```bash
sudo -u postgres psql -d old_database -c "
  DELETE FROM pipeline.leads WHERE name !~ '^[A-Z][a-zA-Z''-]+ [A-Z][a-zA-Z''.-]+( [A-Z][a-zA-Z''.-]+)*$'
     OR (email IS NULL AND (phone IS NULL OR phone = ''));
  DELETE FROM pipeline.altair_inbox WHERE status='pending'
    AND full_name !~ '^[A-Z][a-zA-Z''-]+ [A-Z][a-zA-Z''.-]+( [A-Z][a-zA-Z''.-]*)*$';
"
```

For 1M+ row tables (oliabo_leads), individual batch DELETEs may time out. Accept the old DB will be retired in place — the useful data is gone.

## Step 5 — Set Up Auto-Drain Cron

**⚠️ Do NOT use this step unless the user explicitly asks for staging tables.** Brian rejected this pattern.

If a staging-drain cron IS needed:

```python
# Cron script
empty_cycles = 0
while True:
    raw = fetch_batch()
    if not raw:
        empty_cycles += 1
        if empty_cycles >= 3:
            break
        time.sleep(SLEEP_BETWEEN)
        continue
    empty_cycles = 0
    # ... process batch ...
```

## References

- **`references/migrate_all_oliabo.py`** — Production migration script used for the Jun 2026 `ecosystem_central → people_unified` consolidation. Canonical example of the tracking table + OFFSET-Filter + two-stage fetch pattern. 91,933 records migrated, trivially restartable.
- **`references/sqlite-to-people-unified-migration.md`** — SQLite → `people_unified` migration pattern (YC founders): schema mapping to `people.people` + `business_affiliations`, LinkedIn-URL-based dedup (not name-based), name-splitting, and the `source`/`tags`/`extra_data` convention.
- **`references/session-search-recovery.md`** — How to extract emails/phones from JSONB arrays in Gamma-era dossier tables. Batch INSERT pattern, match rate expectations.
- **`references/geo-tag-normalization.md`** — Consolidating geographic tags, legacy zone mapping, and priority enrichment tag allocation.
- **`references/cross-db-copy-technique.md`** — How to move data between two PostgreSQL databases when cross-DB queries are impossible. Server-side COPY vs client-side \\\\copy, STDIN pipe alternative.
- **`references/server-inventory.md`** — Full PostgreSQL server inventory: list every database, schema, table, and size in two queries. Access pitfalls and production results.
- **`references/geo-tag-normalization.md`** — Consolidating inconsistent geographic tags, migrating legacy zones (prior_lake → edina_25mi/50mi), and adding priority enrichment tags for multi-agent routing.

## Pitfalls**: Always check and delete child records first. `DELETE FROM relationships WHERE parent_id IN (...)` before deleting from the parent table.
- **`!` in passwords triggers bash history expansion**: Never pass a password with `!` directly in a terminal command. Use `set +H` first, Python `subprocess.run` with `env=dict`, or `.pgpass` file. Python's `subprocess.run` with an env dict is cleanest — bash never touches the password string.
- **Zombie Postgres queries**: Client-side timeouts in `execute_code` sandboxes leave the PG query running. Use `SELECT pg_terminate_backend(pid)` to kill stuck connections. Check with `SELECT pid, state, wait_event, query FROM pg_stat_activity WHERE state != 'idle'`.
- **Name matching isn't perfect**: Business names, roles ("Personal Trainer"), and descriptions ("Enterprise Edina") pass simple regex checks. The strict filter `^[A-Z][a-z]{2,} [A-Z][a-z]{2,}$` catches most but not all. For higher precision, check against known business patterns or require an email domain match.
- **Kill signal from schema drop (exit code -1):** When a background process is reading from a table and the schema is dropped with CASCADE, PostgreSQL terminates the worker's connection with a fatal error. The subprocess exits with code -1 (killed/signaled). `ON CONFLICT DO NOTHING` means whatever was already inserted survives, but in-flight records are lost. Always let extraction complete before dropping the source.
- **Cron scripts must be in ~/.hermes/scripts/**: The Hermes cron system requires scripts relative to `~/.hermes/scripts/`. Create a shell wrapper there that calls the actual script.
- **`execute_code` sandbox has a 60s timeout**: Long-running `subprocess.run()` calls for DELETE or INSERT may time out. Use `terminal()` with `timeout=300` instead, or run the script in `background=True`.
- **Multiple users, different access**: `memory_writer` had TCP access to old DB via password. `successbrian` has Unix socket access to new DB without password. The rewired script must match the correct user + auth pattern.
- **Cross-database NOT EXISTS subquery is impossible**: PostgreSQL cannot reference another database inside a subquery. `SELECT ... FROM old_db WHERE NOT EXISTS (SELECT 1 FROM new_db.people.tracking ...)` fails silently. Fix: fetch candidates from old DB, then filter against the tracking table in Python using a set, then process the remaining.
- **DELETE timeout leaves ghost records**: Batch `DELETE FROM old_table WHERE id IN (list)` can timeout on large tables (15s default in migrate scripts). When it times out, the records remain in old DB with their original status — you can't tell they were already migrated. Fix: use a tracking table in the target DB so the migration is idempotent even when DELETE fails. Never rely on the old DB's status column to determine what was migrated.
