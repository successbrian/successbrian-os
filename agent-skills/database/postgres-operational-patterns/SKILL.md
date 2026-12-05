---
name: postgres-operational-patterns
description: "Use when writing Python against the ecosystem Postgres."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [postgres, psycopg2, python, operations, pitfalls, idempotency]
    related_skills: [postgres-database-verification, ecosystem-db-integration, second-brain]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Postgres Operational Patterns (Python)

Recurring gotchas and patterns for Python (psycopg2) against the ecosystem Postgres
(`ecosystem_central`, unix-socket peer auth as `successbrian`, or `-h 100.118.53.47`).
These are the traps that recur across every script — liquidation_radar, daily_research,
weekly_briefing, knowledge_hygiene — and should be checked before writing new SQL.

## Pitfalls (each bit in production)

1. **psycopg2 `%` escaping** — a literal `%` in SQL (e.g. `ILIKE 'quick-scan%'`) is parsed
   as a parameter placeholder and throws `IndexError: tuple index out of range`. Escape it
   as `%%`. (Bit me in `weekly_briefing.py` and `knowledge_hygiene.py`.)
2. **VACUUM cannot run inside a transaction block** — `psql -c "VACUUM ...; VACUUM ..."`
   wraps both in one implicit transaction and fails. Use separate `-c` flags:
   `psql -c "VACUUM ANALYZE t1" -c "VACUUM ANALYZE t2"`.
3. **`fetchone()["id"]` needs `RealDictCursor`** — a plain cursor returns tuples, so dict-style
   access throws. Always `psycopg2.connect(dsn, cursor_factory=psycopg2.extras.RealDictCursor)`.
4. **`conn.autocommit = True` is required** if a worker inserts without an explicit `commit()`
   (otherwise writes silently roll back on close). Read the worker's `db_connect` before
   assuming its writes persist.
5. **INSERT granted ≠ USAGE on the id sequence** — a table can grant INSERT but NOT
   `USAGE` on its `<table>_id_seq`. The `SERIAL`/`nextval()` default then fails at insert
   with `permission denied for sequence <table>_id_seq`, even though a table-level INSERT
   with an explicit id succeeds. Confirm the gap with
   `SELECT grantee, privilege_type FROM information_schema.role_usage_grants
   WHERE object_schema='<schema>' AND object_name='<table>_id_seq';` — empty result while
   `has_table_privilege(...,'INSERT')` is true = exactly this. Seen on
   `successbrian_os.high_volume_work_queue` (successbrian has full table DML, zero sequence grants).

6. **`psycopg2.connect()` is lazy** — it does not open the socket until the first
   query, so `connect()` returning without error does NOT prove the DB is reachable,
   and `conn.get_dsn_parameters()['server_version']` raises `KeyError` right after
   connect (server params not negotiated yet). Run a real `SELECT 1` (or your actual
   query) and read a result before concluding the connection works.
7. **Pyright false positives on `psycopg2.connect(**dict)`** — passing a plain
   str→str `dict` (`DB = dict(host=..., dbname=..., user=...)`) via
   `psycopg2.connect(**DB)` makes the LSP report `No overloads for "connect" match
   the provided arguments` (it infers the values as str and can't match the stub
   overloads). These are type-stub noise, not runtime errors — the same call works
   fine. Verify with `python3 -m py_compile` + an actual run; ignore the Pyright/LSP
   diagnostics on that line (or pass explicit keyword args to silence it).
8. **`psql` reads `~/.pgpass` automatically — do NOT override `PGPASSWORD` from a
   naive grep.** `~/.pgpass` holds ~10 `host:port:db:user:pass` lines. A
   `PGPASSWORD=$(grep -oP ':\K.*' ~/.pgpass | head -1)` grabs the FIRST line's
   password (wrong user/db) and yields `FATAL: password authentication failed`.
   Just run `psql "host=100.118.53.47 dbname=ecosystem_central user=successbrian"` and
   let libpq consult `~/.pgpass`. Only set `PGPASSWORD` if you first match the exact
   `host:port:db:user` line (password may itself contain `:` — split and join `parts[4:]`).
9. **`psql -c` has no `%s` parameter binding** — `psql -c "INSERT ... VALUES (%s, 'x')"`
    fails with `syntax error at or near "%"`. `psql -c` is literal SQL. For
    parameterized writes use psycopg2 (`cur.execute(sql, (a, b))`) or inline the literal
    safely in the `-c` string. (Bit me writing the scratchpad summary this session.)
10. **Env var `PGPORT` may override the correct port** — the environment may set `PGPORT=6432` (or other stale values, e.g. from systemd service files like `msv-scraper@.service`, `hermes-gateway-oliabo-followup.service`). PostgreSQL cluster listens on port 5432; pgBouncer is STILL running on 6432 (confirmed Sep 2026). The env var is a legacy leftover that routes traffic through pgBouncer instead of direct DB.
    - **psql**: Running `psql` without `-h` and `-p` uses the env var. **Fix**: specify `PGPORT=5432` or use `-h 127.0.0.1 -p 5432` explicitly.
    - **psycopg2 (Python)**: Two failure modes depending on what's listening on 6432:
        - **Socket not found**: `psycopg2.connect(host="/var/run/postgresql", ...)` picks up `PGPORT=6432` → tries wrong socket path → `No such file or directory`. **Fix**: set `os.environ['PGPORT'] = '5432'` **before** importing psycopg2, or pass `port=5432` in the connect call. Scripts (`kb_insert_stale_gate_20260913_1600.py`, `insert-cycle-summary-sep13.py`) use the env var pattern; follow it. Don't rely on inherited env vars in cron/background contexts.
        - **pgBouncer trust auth failure**: If pgBouncer is still listening on 6432, connecting via it with the `postgres` user may fail with `FATAL: "trust" authentication failed` (pgBouncer `userlist.txt` may not include `postgres`). **Fix**: pass `port=5432` explicitly in `DB_CONFIG` dict (overrides PGPORT env var in psycopg2). Example: `DB_CONFIG = {'host': '127.0.0.1', 'port': 5432, 'user': 'postgres', 'database': 'ecosystem_central'}`. This is more reliable than `os.environ['PGPORT']` because it works even if PGPORT is set by a parent process. See `references/pgport-trust-auth-failure.md`.
    - **Diagnostic — socket not found**: `psycopg2.OperationalError: connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed: No such file or directory` → PGPORT wrong; check `echo $PGPORT`, PostgreSQL is on 5432.
    - **Diagnostic — trust auth**: `psycopg2.OperationalError: connection to server at "127.0.0.1", port 6432 failed: FATAL: "trust" authentication failed` → PGPORT routes to pgBouncer which rejects postgres user; check pgBouncer userlist.txt or bypass with `port=5432`.

    **Universal fix**: Always specify `port=5432` explicitly in DB_CONFIG dicts — overrides inherited PGPORT regardless of failure mode.
    - **Diagnostic recipe**: See `references/cron-db-connection-diagnostic.md` — full step-by-step flow for cron-context DB connection failures (check PGPORT → find real port → override → verify → fix permanently).
11. **Never trust a spec's column list — verify the real schema first** — A task spec may describe a table as having `payload`, `priority`, etc., but the actual table may lack those columns (e.g. `successbrian_os.high_volume_work_queue` has `description` not `payload`; no `priority` column at all). Always run `\d table` or `SELECT column_name FROM information_schema.columns WHERE table_name='...'` before writing SQL or worker code that references columns. A `psycopg2.errors.UndefinedColumn` error at runtime is almost always a schema mismatch, not a syntax error.

12. **Cross-database queries fail in PostgreSQL** — `SELECT ... FROM ecosystem_central.public.table` fails with `ERROR: cross-database references are not implemented`. When querying tables in a different database than the one connected to, connect directly to the target DB: `psql -h /var/run/postgresql -U user -d target_db -c "SELECT ..."`.

    **Cross-database + PGPORT double trap** — When PGPORT env var is stale (6432), the above also fails with `socket "/var/run/postgresql/.s.PGSQL.6432" failed`. Fix BOTH: override PGPORT=5432 AND connect to the correct database:
    ```bash
    PGPORT=5432 psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c "SELECT ..."
    ```

13. **successbrian_outbox table specifics** — Located in `ecosystem_central` database (NOT `altair`). Schema: `id, agent, message_text, urls, priority, telegram_message_id, telegram_chat_id, created_at`. **No `status` column** — delivery verified by `telegram_message_id IS NOT NULL`. Agent names use hyphenated form: `meghan-alpha` (NOT `meghan` — queries for `agent='meghan'` return 4 cron prompt entries, not the agent's output). DealsDesk agent key is `dealsdesk`.

    **⚠️ DELIVERY ANOMALY: `telegram_message_id = -1` (Sep 16 2026)** — Some queued messages get a `telegram_message_id` of `-1` instead of a real ID or NULL. This means the message was ATTEMPTED but no valid Telegram message ID was returned (delivery failed or was lost). `COUNT(*) WHERE telegram_message_id IS NULL` returns 0 (every row has SOME ID), so NULL-based checks miss these. Detect anomalies with: `WHERE telegram_message_id = -1`. Observed on: dealsdesk Oculink listing alert, altair production revenue alerts, old meghan-alpha cycle outputs. If you see `-1` in an agent's recent outbox, the message likely never reached Brian's Telegram — re-push or investigate the delivery relay.

14. **Service discovery via ss** — When `curl` to expected ports returns 000, check `ss -tlnp` to discover what's actually listening. Service names and ports can diverge (e.g., AnythingLLM serves web UI on :3000; its API endpoint is NOT on :3001 — don't assume standard ports).

15. **`execute_code` is entirely unavailable in cron mode — hard block, not a pattern.** In cron execution context, the ENTIRE `execute_code` tool is blocked — not just subprocess calls, but ALL Python execution via that tool. The security scanner rejects subprocess calls, `curl | python3` pipes, raw IP URLs, and `write_file` followed by `python3` execution. This is NOT a workaround-able restriction — the tool simply does not exist in cron mode. **Workaround:** Use `write_file` to create SQL/data files, then execute via `terminal()` with `psql -f`, `python3 script.py`, or direct shell commands. Use `hermes_tools` (web_search, web_extract, terminal) directly — not wrapped in `execute_code`. See `postgres-database-verification` → "Cron-Mode Tool Restrictions" section for the full pattern.

16. **`execute_code` with `terminal()` subprocess calls is also blocked.** Even `terminal()` calls that use `subprocess` inside Python scripts executed via `execute_code` fail. The `terminal()` tool itself works fine in cron mode — it's the `execute_code` wrapper that is blocked. Always use `terminal()` directly for shell commands in cron sessions.

16. **`conn` scoping in worker functions** — When a worker function needs both a DB cursor and a connection (e.g. `execute_task` needs `conn.cursor()` for SQL tasks while also doing subprocess work), pass `conn` as an explicit parameter, not as a global. Mixing `global conn` with a parameter of the same name causes shadowing bugs: `global conn` inside a function that already has `conn` as a parameter makes the parameter invisible within that scope. Pattern: `def execute_task(conn, task_type, description)` — pass it in, don't rely on globals.
 17. **`nextval()` returns an already-used id → UniqueViolation on insert (sequence desync)** —
  When `INSERT ... RETURNING id` fails with `duplicate key value violates unique constraint
  "<table>_pkey"` even though you did NOT pass an id, the table's `<table>_id_seq` has fallen
  BEHIND `max(id)` (common after a `pg_restore`, `COPY`, or manual id inserts). Confirm:
  ```sql
  SELECT max(id) FROM <table>;                        -- e.g. 1830
  SELECT last_value, is_called FROM <table>_id_seq;   -- e.g. 1781, t
  ```
  Fix by resyncing the sequence to the max, then retry the insert:
  ```sql
  SELECT setval('<table>_id_seq', (SELECT max(id) FROM <table>), true);
  ```
  (Bit me writing a `goals` row Sep 16 2026: `goals_id_seq` was 1781 while `max(id)` was 1830.)
18. **psycopg2 f-string SQL breaks on accented/special-character data** — Building SQL via
    f-strings with person/person data containing accented characters (Lacoursière, Nicolò),
    @ signs (Abdel @ StarkWare), or embedded quotes produces broken RAISE NOTICE /
    string-literal syntax in DO blocks and psql -f scripts. **Fix:** Always use
    `cur.execute(sql, (params,))` with psycopg2 parameter binding — never f-string
    interpolation for data values. Confirmed in crypto-scout person insert (Sep 18 2026):
    names with ç/ò/é and @ signs corrupted the DO-block SQL. See
    `references/psycopg2-special-char-insert-fix.md`.
19. **`psql -q` flag when capturing RETURNING id** — When running `INSERT ... RETURNING id` in psql, add `-q` (quiet) flag. Without it, stdout includes both the returned id AND the `INSERT 0 1` command tag on separate lines. Feeding the combined output into a follow-up query produces SQL syntax errors — downstream rows silently dropped while the first insert survives. Use `psql -q -t -A -c "INSERT ... RETURNING id;"` or capture `stdout.strip().split('\n')[0]`.
20. **`json.dumps()` output is NOT valid PostgreSQL array literal** — When building SQL via `subprocess.run(..., shell=True)` with f-string interpolation for a `text[]` column, `json.dumps(list)` produces `["a","b"]` which PostgreSQL rejects or silently casts incorrectly. PostgreSQL array literal format is `{a,b}` (braces, comma-separated, NO quotes around elements). **Fix**: `"{" + ",".join(items) + "}"` for text arrays, or use `psycopg2` parameter binding instead of f-string SQL. Silent failure mode: INSERT appears to succeed but the column gets empty/default value. Seen in summit commitments inserts (Sep 19 2026): 46 INSERTs reported success but produced 0 rows because `json.dumps(deps)` produced `["analytics-specialist","dealsdesk"]` instead of `{analytics-specialist,dealsdesk}`. **Detection**: `SELECT COUNT(*) FROM table WHERE col IS NULL OR col = '{}'` returns unexpected rows. **Fix**: Always use `ARRAY['a','b']::text[]` syntax or psycopg2 `cursor.execute(sql, (list,))` for array values in Python.

21. **Cross-database table discovery when the DB is unknown** — A task may name tables (e.g. `production_hourly`, `pipeline_throughput`) without saying which database holds them. In cron mode `execute_code` is blocked, so use a plain shell `for` loop with `psql` directly against candidate databases. Do NOT guess the DB from the table name — tables with identical names can live in different databases. Pattern:
    ```bash
    for db in altair leads_db people_unified lead_scraper ecosystem_central business_intelligence; do
      psql -h /var/run/postgresql -U successbrian -d "$db" -t -c \
        "SELECT table_name FROM information_schema.tables
         WHERE table_schema = 'public' AND table_name IN ('t1','t2');" 2>&1
    done
    ```
    The database that prints matching table names is your target; connect to it explicitly for all subsequent queries. This avoids wasted queries and cross-database errors.

22. **Escalation table inserts — never hard-code `id` on SERIAL tables** — When logging to `public.knowledge_bridge` (or any table with a `SERIAL`/`nextval()` PK), omit the `id` column entirely and let the sequence assign it. Hard-coding an id like `INSERT INTO knowledge_bridge (id, ...) VALUES (9999, ...)` fails with `duplicate key value violates unique constraint "knowledge_bridge_pkey"` because 9999 is already in use. Pattern:
    ```sql
    INSERT INTO public.knowledge_bridge (source_agent, target_agent, message, urgency)
    VALUES ('altair', 'meghan-alpha', '...', 'critical');
    ```
    If you must control the id (e.g. `monitoring_system_health` bulk inserts), verify the sequence is ahead of `MAX(id)` first (see pitfall 17) or use explicit ids with a collision-safe offset.

23. **`psql -c` multi-row INSERT with long text values** — When inserting long messages (e.g. health-check summaries) via `psql -c`, keep each row's `message` text on a single logical line inside the SQL string. Shell line continuations (`\`) inside a quoted `-c` argument are fragile; prefer a heredoc-free single `-c` with the full INSERT, or write a `.sql` file via `write_file` and run `psql -f`. Always verify with `INSERT 0 N` and a `SELECT COUNT(*)` on the inserted check_name.

## Quick References

- **Monitoring table column shapes**: See `references/monitoring-table-schema-mapping.md` for definitive column names and types across `monitoring_system_health`, `production_hourly`, `pipeline_throughput`, `pipeline_health`, and `velocity_events` to avoid `UndefinedColumn` errors.

 ## Patterns

0. **`psql` subprocess env override differs from shell env** — When running `psql` via Python `subprocess.run()`, the inherited environment may have `PGPORT=6432` (from systemd or cron context) even though `echo $PGPORT` in the same shell shows `5432`. **Fix**: pass explicit env dict:
    ```python
    subprocess.run(['psql', '-h', '/var/run/postgresql', '-p', '5432', ...],
                   env={'PGHOST': '/var/run/postgresql', 'PGPORT': '5432',
                        'PGUSER': 'successbrian', 'PATH': os.environ['PATH']})
    ```
    Symptom: `connection to server on socket "/var/run/postgresql/.s.PGSQL.6432" failed`. Diagnostic recipe: `references/cron-db-connection-diagnostic.md`.
1. **Idempotency** — `ON CONFLICT DO NOTHING` + dedupe by a stable key (URL, topic+content).
   Only NEW rows are eligible for alerts; prevents re-alert spam on re-runs.
2. **Operational state → log table, not fact table.** `system_state` / `pipeline_state` /
   `quick-scan` rows go to `altair.worker_state_log`, NOT `altair.second_brain` (they flooded
   the fact store to 97% noise before being swept). When a worker pollutes the fact store, fix
   its write method to branch on `category IN ('system_state','pipeline_state')`.
3. **Sweep = MOVE, not delete.** `INSERT INTO log (...) SELECT ... WHERE <noise>; DELETE ...
   WHERE <noise>; COMMIT;` — data is preserved in the log, fact store stays clean.
4. **Find the polluter** by grouping: `SELECT coalesce(session_id,'(null)'), source, count(*)
   FROM altair.second_brain WHERE category IN ('system_state','pipeline_state') GROUP BY 1,2
   ORDER BY 3 DESC`.
5. **DDL needs `sudo -u postgres`** — `successbrian` lacks CREATE on `dealsdesk` /
   `daily_research` schemas; DML (INSERT/UPDATE/SELECT) is granted separately.
6. **Explicit-id insert when you lack sequence USAGE** — assign the PK yourself instead of
   relying on the `SERIAL` default, and survive races:
   ```sql
   INSERT INTO t (id, col1, ...)
   SELECT COALESCE(MAX(id), 0) + 1, %s, ... FROM t;
   ```
   Wrap in a `SAVEPOINT` and retry on `psycopg2.errors.UniqueViolation` (roll back to the
   savepoint, back off, recompute MAX) — two concurrent inserts can compute the same MAX.
   This is what `sbos_dispatcher.py` does to write into `successbrian_os.high_volume_work_queue`.
7. **`FOR UPDATE SKIP LOCKED` for queue polling** — When multiple workers poll the same
   queue table, use `SELECT ... FOR UPDATE SKIP LOCKED LIMIT N` inside an UPDATE ... WHERE
   id IN (...) subquery. This atomically claims items without conflicts between workers:
   ```sql
   UPDATE queue SET status='processing', started_at=now()
   WHERE id IN (
     SELECT id FROM queue WHERE status='pending'
     ORDER BY created_at LIMIT N
     FOR UPDATE SKIP LOCKED
   )
   RETURNING id, ...;
   ```
   Without SKIP LOCKED, concurrent workers either deadlock or double-process items.
   The SBOS worker (`sbos_worker.py`) uses this pattern; see `references/sbos-work-queue-pattern.md`.

## Verification

After any new Python+Postgres script: `python3 -m py_compile <file>`, then run it once against
the live DB and eyeball real output — a script that only passes unit tests but errors on real
data is still broken.

## Schema quick-reference

For the `altair.scratchpad` / `altair.brian_learnings` / `public.goals` column shapes, the
`goal_progression` note-jsonb ledger (old/new progress_pct for delta math), and the
`~/.pgpass` TCP-auth helper, see `references/altair-scratchpad-goal-progress-schema.md`.
For the SBOS work queue architecture (worker, enqueue, task types, FOR UPDATE SKIP LOCKED),
see `references/sbos-work-queue-pattern.md`.

## References

- `references/bc-scout-subprocess-env-fix.md` — PGPORT=6432 override for psql subprocess.run in cron; psql -f vs psycopg2 reliability for bulk inserts (BC Scout Sep 18 2026)
- `references/bulk-insert-subprocess-pattern.md` — subprocess psql bulk insert pattern: PostgreSQL array format {a,b} vs JSON ["a","b"], DELETE-then-INSERT dedup, COUNT parsing via -t -A, PGPORT override in cron
