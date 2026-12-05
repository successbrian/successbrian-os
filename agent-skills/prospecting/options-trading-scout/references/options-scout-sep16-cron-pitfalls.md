# Options Scout Sep 16 — Cron DB Write Pitfalls

## Session: Sep 16 2026 cron job

## Problem 1: Python subprocess.run() psql INSERT/UPDATE silently drops data

When using Python `subprocess.run()` to execute `psql` commands in cron jobs,
INSERT and UPDATE operations reported success (`INSERT 0 1`, `UPDATE 1`) but
data did **not** persist in the database.

Affected operations this session:
- `INSERT INTO people.emails` — 3 emails silently dropped (Matvey Kuk, def-mycroft, Ralf Waldukat)
- `UPDATE people.people SET primary_email` — 3 updates silently dropped

**Root cause:** Python subprocess environment / PostgreSQL connection context differs from direct terminal invocation. The subprocess.run() call appeared to succeed but the transaction was never actually committed.

**Fix:** Use direct `terminal()` psql commands instead of wrapping psql in Python subprocess.run(). For bulk operations, use a single multi-statement psql command.

**Verification:** After every insert/update, run a SELECT query to confirm the data actually persisted. Never trust the subprocess return code alone.

## Problem 2: psql -h /var/run/postgresql fails in cron

Cron jobs cannot connect via the default Unix socket path `/var/run/postgresql/.s.PGSQL.6432`.

**Fix:** Use `psql -h 127.0.0.1 -U successbrian -d DB` with `PGPASSWORD=memory_writer` env var set.

## Problem 3: curl | python3 BLOCKED in cron

Cron jobs cannot use pipe syntax. Write scripts to files first via `write_file`, then execute with `terminal('python3 /tmp/script.py')`.

## Verified Working Pattern (post-Sept 16)

For any DB write in cron jobs:
1. Write Python script to `/tmp/` via `write_file` (for logic)
2. Run individual DB operations via `terminal()` with direct psql commands
3. After each write, verify via SELECT query
4. For bulk inserts, batch into single psql command string
5. Set `PGPASSWORD` via env var, never via -w flag alone
