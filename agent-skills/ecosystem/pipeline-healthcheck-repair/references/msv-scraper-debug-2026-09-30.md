# MSV Scraper Stall — 3-Bug Root Cause + Fix (2026-09-30)

A "hit rate 13.5%" symptom on the MSV enrichment pipeline (`verified-msv-scraper@1..12`)
turned out to be **three stacked bugs**, not one. This is a canonical example of a
silently-stalled worker: services showed `active (running)` but wrote zero data for 3 days.

## The 3 bugs (in order of discovery)

### Bug 1 — Daemon child process died, no self-healing
- All 12 `verified-msv-scraper@N` services were `active (running)` but there were **zero
  `firefox` processes** — each scraper's Playwright Firefox browser had crashed after the
  Sep 27 startup, but the Python parent kept running.
- Log signature: every scrape logged `Browser.new_context: Target page, context or browser
  has been closed`.
- Root cause in code: `context_count` was set/reset in `launch_browser()` and checked
  (`if context_count >= MAX_CONTEXTS_PER_BROWSER`) but **never incremented anywhere** — the
  restart branch was dead code. No `browser.is_connected()` liveness guard either.
- Fix: add `not browser.is_connected()` to the restart condition in the main loop, and wrap
  `browser.close()` in try/except so a dead browser doesn't hang the shutdown path.

### Bug 2 — Orphaned mapping rows → FK violation → transaction-abort cascade
- The dedupe job (`msv_dedupe_20260909.py`) deleted "loser" rows from `people.people` but
  left `verified_profile_map` pointing at them (3,425 orphans found via:
  `SELECT COUNT(*) FROM verified_profile_map v WHERE NOT EXISTS (SELECT 1 FROM people.people p WHERE p.id = v.person_id)`).
- `_find_or_create_profile()` returned the dead `person_id` for those profile URLs, so every
  `INSERT INTO people.phones/emails/addresses` failed with `violates foreign key constraint
  "<table>_person_id_fkey"`.
- **The amplifier**: the write helpers used `except Exception: pass` with **no `conn.rollback()`**.
  A single failed INSERT left the psycopg2 connection in an aborted transaction, so every
  subsequent statement failed with `current transaction is aborted, commands ignored until end
  of transaction block`. This also killed `_mark_person_verified` and `_complete_task`, so
  tasks never completed → got reset to `pending` → re-claimed → infinite loop. Zero person
  writes per day, but the process looked busy.
- Fix: (a) `JOIN people.people` in the existing-mapping SELECT so orphaned mappings aren't
  returned, then `DELETE` the dead mapping before the create-new path; (b) add
  `conn.rollback()` in every `except` block in the write helpers.

### Bug 3 — Nonexistent column in INSERT (new-person creation 100% broken)
- `_find_or_create_profile()`'s create-new path did
  `INSERT INTO people.verified_profile_map (profile_url, person_id, source)` but the table had
  no `source` column (only `profile_url, person_id, profile_name, search_person_id, created_at`).
- This bug was **masked** by bug 2: the orphan-return path was hit first, so the create-new
  path (and its broken INSERT) never ran. Fixing bug 2 exposed it.
- Fix: use the real columns `(profile_url, person_id, profile_name, search_person_id)`.

## Diagnostic sequence that worked (fast, in order)

1. `systemctl is-active verified-msv-scraper@{1..12}.service | sort | uniq -c` — all "active",
   but that's misleading.
2. `journalctl -u verified-msv-scraper@1.service -n 30` — found the error signature.
3. `ps aux | grep -i firefox | wc -l` — **0** firefox processes despite 12 "running" scrapers.
   This was the "aha": the child process was gone but the parent lived on.
4. `psql ... -c "SELECT COUNT(*) FROM people.people WHERE msv_date >= CURRENT_DATE"` — **0**
   writes today (confirms stall, not just noise).
5. `sudo grep -A2 "violates foreign key" /var/log/postgresql/postgresql-16-main.log` — found
   the REAL first error (FK violation on a specific person_id), not the "transaction is
   aborted" cascade that appeared in the app log.
6. Traced the code path: orphaned mapping → dead person_id → FK fail → no rollback → cascade.

**Key rule**: "current transaction is aborted" is ALWAYS a cascade. Find the FIRST error in
the postgres log (usually a FK/constraint violation), not the cascade in the app log.

## Operational patterns hit along the way

- **`systemctl restart` hangs on graceful shutdown** when the scraper's SIGTERM handler waits
  for the current scrape cycle and the browser is dead (browser.close() hangs). One service
  stays `deactivating` forever. Fix: `systemctl kill -s SIGKILL <unit>`, then
  `systemctl reset-failed <unit>`, then `systemctl start <unit>`.
- **`pkill -f "pattern"` self-match footgun**: if the pattern appears in your own shell's
  command line, `pkill -f` kills its own shell (exit -9). Avoid `-f` with a pattern that the
  command itself contains; use `pgrep -af` first to list, then kill by PID.
- **Playwright `browser.is_connected()` is a synchronous method** (`def is_connected(self) -> bool`)
  in both sync and async APIs — no `await`.

## Verification after fix
- `msv_date >= CURRENT_DATE` count went 0 → 25 → 58 → 88 within ~20 min (writes flowing).
- `SELECT COUNT(*) FROM people.emails WHERE created_at > NOW() - INTERVAL '10 minutes'` went 0 → 43.
- Errors (`does not exist` / `transaction is aborted` / `violates foreign key`) dropped to 0.
- Logs showed `✨ NEW person` and `✅ Done — N new persons created` again.
