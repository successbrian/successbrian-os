---
name: database-permission-handling
title: Database Permission Handling
description: Handle Postgres permission errors in SuccessBrian ecosystem.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Database Permission Handling

## Trigger
Use when encountering "permission denied" errors when querying PostgreSQL tables in the SuccessBrian ecosystem.

## Steps
1. **Verify current database**: Check which database you are connected to (e.g., `SELECT current_database();`).
2. **Check schema**: Ensure you are querying the correct schema (e.g., `SELECT current_schema();`).
3. **Test access**: Run a simple `SELECT COUNT(*) FROM table LIMIT 1;` to verify permissions.
4. **Try alternative databases/schemas**: If access is denied, try:
   - Different databases (e.g., ecosystem_central, people_unified, altair, leads_db)
   - Different schemas (e.g., altair schema for mlm_companies)
5. **Check role permissions**: Verify that your database role has SELECT privileges on the table.
6. **Use fully qualified names**: Always use `database.schema.table` when cross-database querying is needed.
7. **Log and alert**: If permissions are missing and cannot be resolved, log the issue and alert the appropriate team (e.g., infrastructure).

## Pitfalls
- Assuming all tables are in the `public` schema (some are in `altair` or other schemas).
- Forgetting that different services use different databases (e.g., enrichment uses `enrichment` database).
- Not checking if the table exists in the current database/schema before querying.

## DDL vs DML (who can create tables/indexes)
- **`memory_writer`** (read + DML): can `SELECT`, `INSERT`, `UPDATE`, `DELETE` on
  `people.*` tables. It CANNOT `CREATE TABLE` / `CREATE INDEX` (no CREATE on schema,
  not the table owner) — a `CREATE TABLE` will fail with `permission denied for schema people`.
  **Also cannot write to `altair.*` tables** (e.g. `altair.second_brain`) — those grant DML
  to `successbrian`, not `memory_writer`. If a second_brain INSERT fails with permission
  denied, switch to `-U successbrian`.
- **`postgres`** (owner, via `sudo -u postgres psql`): owns the `people` schema/tables;
  required for all DDL (`CREATE TABLE`, `CREATE INDEX [CONCURRENTLY]`, `GRANT`).
- **Pattern for a new table:** create it as postgres, then grant DML so workers/scripts
  running as `memory_writer` can write:
  ```sql
  sudo -u postgres psql -d people_unified -c "CREATE TABLE IF NOT EXISTS people.<t> (...);"
  sudo -u postgres psql -d people_unified -c "GRANT SELECT,INSERT,UPDATE,DELETE ON people.<t> TO memory_writer;"
  sudo -u postgres psql -d people_unified -c "GRANT USAGE,SELECT ON SEQUENCE people.<t>_id_seq TO memory_writer;"
  ```
- `CREATE INDEX CONCURRENTLY` must run as the table owner (postgres), not memory_writer.
- **`dealsdesk` schema (ecosystem_central)**: owned by `postgres`. `successbrian` has
  DML (SELECT/INSERT/UPDATE) but NOT CREATE — same pattern as `people`/`memory_writer`.
  Create via `sudo -u postgres psql -d ecosystem_central`, then
  `GRANT SELECT,INSERT,UPDATE ON dealsdesk.<t> TO successbrian,dealsdesk,altair;`
  plus `GRANT USAGE,SELECT ON SEQUENCE dealsdesk.<t>_id_seq TO successbrian,dealsdesk,altair;`
- **`altair` schema (ecosystem_central)**: owned by `postgres`. `successbrian` has
  DML (SELECT/INSERT) on most tables (e.g. `altair.second_brain`, `altair.brian_decisions`,
  `altair.recheck_registry`). `memory_writer` does NOT have DML on `altair.*` — do NOT use
  for second_brain writes or other altair schema operations. Switch to `-U successbrian`.
- **Cron + peer auth**: a script using `psycopg2.connect(host="/var/run/postgresql",
  user="<role>")` relies on peer auth, which only works when the OS user == DB role.
  A cron entry running as `root` fails with "Peer authentication failed". Run such
  cron entries as the DB role (cron.d 6th field), and log to a role-writable path
  (`/home/<agent>/logs/`), not `/var/log/sbos/` (root-only). Root cron scripts instead
  shell out with `sudo -u postgres psql`.

## References
- references/ecosystem-databases.md: Overview of databases and schemas in the ecosystem.