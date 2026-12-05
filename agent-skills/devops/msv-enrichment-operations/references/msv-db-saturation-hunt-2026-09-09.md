# DB Saturation Hunt — 2026-09-09 (load 51, feeder/worker stalls)

Context: after the metric overhaul the DB stayed pegged (load 51, 55 active
queries, some 16-42 min). Feeder cleanup ticks and scraper claims stalled.
Root cause was NOT MSV — two Oliabo-side processes were full-scanning the
209M-row people.people table for days.

## The two offenders (both found via pg_stat_activity → ss → ps parent chain)

1. **scout-worker.service** (systemd, ran 7 days, PID ppid=1 orphaned python
   scout_worker.py). Repeatedly ran:
   `SELECT id, first_name, last_name, source, city, state, tags FROM people.people
    WHERE status='new' AND (city ILIKE '%Fresno%' OR ... 17 cities ...)
    ORDER BY created_date ASC LIMIT 100`
   No index can serve 17 × ILIKE '%city%' + ORDER BY created_date → 8-16 min seq
   scans, on repeat, for a week. Fix: `systemctl stop` + `disable` (removed from
   multi-user.target.wants). Oliabo's own 4am dream doc had flagged the class:
   people.people (209M) queries MUST use GIN `@>` containment
   (`extra_data @> '{"k":"v"}'`), NOT `extra_data->>'k' LIKE` or ILIKE scans.

2. **route_oliabo_leads_to_zoom_loop.sh** — a `while true; sleep 120` loop that had
   run 5.5 DAYS, plus an hourly cron (run_route_oliabo.sh) calling the SAME script
   → continuously stacking instances of an 8-13 min full scan
   (`extra_data->>'mirror_from' LIKE '%oliabo%'` + city ILIKE + NOT EXISTS
   pipelines, statement_timeout 600s). Fix: kill the loop, flock-guard the cron:
   `0 * * * * /usr/bin/flock -n /tmp/route_oliabo.lock /home/successbrian/run_route_oliabo.sh ...`

3. **Bonus full-scan in the MSV monitor itself**: production_tracker.py
   collect_msv_people ran `SELECT count(*) FROM people.people WHERE
   primary_email IS NOT NULL` HOURLY = 3.5+ min seq scan over 209M rows every hour
   (this was the recurring "people_total FILTER vera"-style killer too). Fix:
   pg_stats estimate:
   ```sql
   SELECT ROUND((1 - null_frac) * reltuples)::bigint
   FROM pg_stats, pg_class
   WHERE pg_class.oid = 'people.people'::regclass
     AND pg_stats.schemaname='people' AND pg_stats.tablename='people'
     AND pg_stats.attname='primary_email';
   ```
   (~483K for primary_email — emails live in people.emails, so a 200M-row answer
   would have been the bug.)

## Durable diagnostic playbook (repeat this chain)

1. `pg_stat_activity` filter `state='active' AND query_start < now()-'4 minutes'` →
   note application_name, client_addr/client_port, identical-query clusters.
   **Identical start-times on several psql = ONE parent spawning N children.**
2. Map client_port → OS PID: `ss -tnp | grep <port>`; walk parents:
   `ps -o pid,ppid,etime,args -p <pid>`.
3. Find the launcher: systemctl unit / crontab / orphaned ppid=1 daemon.
4. Kill order: cancel the QUERIES first (`SELECT pg_cancel_backend(pid)`), then
   stop the parent/unit — canceling children first stops respawn churn.
5. **A killed/timed-out client does NOT cancel its server-side query** — after any
   psql/python timeout, re-check pg_stat_activity and pg_cancel_backend the
   orphaned backend yourself.
6. Children orphaned by a killed parent keep running to completion (up to 16 min);
   load falls in waves. Re-check after ~4-5 min before declaring victory.

## Results & verification

- Load: 51 → 28 in ~10 min after stops; MSV pace stayed ~1,200-1,480/hr throughout
  (proves the saturation was external, not the scraper fleet).
- Feeder tick that had been blocked ~an hour completed within a minute of the DB
  clearing (journal: "terminalized 5000").
- Feeder junk purge extended same session: superseded pending → 'completed',
  junk-name pending → 'failed' (5K each/tick) so scrapers never claim noise.
  Junk-claim waste measured: 168 failed junk claims/day ≈ 0.6% throughput tax.

## Standing rule for 209M-row people.people queries

Never full-scan COUNT/analyze hourly. Allowed: index-only range passes
(msv_date/created_date partial indexes), pg_stats estimates, GIN `@>` containment.
Anything `ILIKE '%x%'` or `->>'k' LIKE` over people.people = saturator; put a
statement_timeout on it until the query is rewritten.

## Phase 2 — bounded rewrites & re-enable (same day, after Brian's "no more full scans" direction)

Both offenders were brought back the RIGHT way instead of left dead:

1. **scout_worker.py rewritten** (`/home/people_enricher/workers/scout_worker.py`):
   - `WHERE status='new' AND created_date > NOW() - INTERVAL '180 days'` (NEW-records
     focus, per Brian) and `ORDER BY created_date DESC LIMIT 100` — old unscouted
     backlog is deliberately left for the self-creating ecosystem to re-surface.
   - `SCAN_INTERVAL` 60 → 300 s (a 60-s cycle on a 209M-row table self-stacks: every
     scan outlives the interval → N concurrent scans).
   - `PGOPTIONS=-c statement_timeout=300000` added to the subprocess psql helpers
     (`sql()`/`sql_rows()`) so a bad plan can never pin the DB again.
   - Partial index to serve it: `CREATE INDEX CONCURRENTLY idx_people_new_created ON
     people.people (created_date) WHERE status='new'`. EXPLAIN shows the planner often
     prefers the FULL idx_people_created_date (parallel backward scan + filter) over
     the partial index — that's fine and LIMIT-bounded; do NOT force-hint.
   - Service re-enabled + restarted; load stayed flat; first bounded scan finished in
     seconds-minutes instead of 16 min.

2. **route_leads_to_zoom_pipeline.py — GIN existence-first pattern** (the executable
   version of the 4am-dream rule). The two mirror_from queries now add
   `p.extra_data ? 'mirror_from'` BEFORE the `->>'mirror_from' LIKE '%oliabo%'`:
   only 42,579 rows carry the key, so the GIN index (idx_people_extra_data, already
   present) narrows the scan ~5,000x and the LIKE is a cheap filter on the bitmap
   result. Semantics-safe: rows without the key never matched the LIKE anyway.
   EXPLAIN confirms `Bitmap Index Scan on idx_people_extra_data`.
   Generic rule: any `extra_data->>'k' LIKE '%v%'` on people.people must first gate on
   `extra_data ? 'k'` (or `extra_data @> '{"k":"v"}'` when the value is exact).

3. **CREATE INDEX CONCURRENTLY trap**: killing the client mid-build (e.g., a 300-s
   foreground timeout) leaves an **INVALID** index behind (`pg_index.indisvalid=f`),
   and a second IF NOT EXISTS run can also die INVALID. Drop it
   (`DROP INDEX CONCURRENTLY IF EXISTS`) and rebuild as a BACKGROUND task with
   notify_on_complete — never hold it in a foreground command you might timeout.

## pgbouncer framing (for Brian-facing explanations)

pgbouncer (active on 127.0.0.1:6432; some MSV scrapers already pool through it)
fixed the CONNECTION-EXHAUSTION failure class. It does nothing for the
EXPENSIVE-QUERY class — a pooled connection still runs a 16-min scan. "DB troubles
are over" was only true for class 1; class 2 needs index/query design (this file).
Say this plainly instead of implying pgbouncer regressed.
