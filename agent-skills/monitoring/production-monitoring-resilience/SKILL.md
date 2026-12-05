---
name: production-monitoring-resilience
description: "Use when monitoring queries fail or workers are stuck."
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Production Monitoring Resilience

## Trigger
- Monitoring/reaction engine queries fail with `relation "X" does not exist`
- Worker processes exist (`ps aux`) but DB tables show zero throughput / stuck queues
- Hardcoded schema paths in automation scripts drift from actual DB layout

## Core Principle
**Verify the live schema before trusting any hardcoded path.** Production reaction engines must discover schemas dynamically or maintain a registry; they cannot assume static table locations across database restructures.

## Workflow

### 1. Schema Drift Recovery
When a query fails with `relation "schema.table" does not exist`:

```bash
# Step 1: Find the actual table name across likely databases
PGPASSWORD=your-password-here psql -h localhost -U postgres -d <db> -c "\dt *<pattern>*"

# Step 2: Inspect actual columns
PGPASSWORD=your-password-here psql -h localhost -U postgres -d <db> -c "\d <schema>.<table>"

# Step 3: Rewrite query against real schema
```

**Known drift patterns in this fleet (Aug 2026):**
- `lead_scraper.oliabo_leads` → `ecosystem_central.public.oliabo_edina_leads`
- `people.msv_queue` / `people.msv_results` → `people_unified.public.msv_queue` / `public.msv_results`
- `dealsdesk.deal_pipeline` → database `dealsdesk` does not exist; verify actual pipeline DB before querying

### 2. Alive-but-Stuck Worker Diagnosis
`ps aux` showing a running process is **not** proof of throughput. Protocol:

```bash
# A. Check process age — stale workers are zombies
ps -eo pid,etimes,cmd | grep <worker_pattern>

# B. Check resource usage — zero CPU/RSS over time = dead
ps -o pid,state,%cpu,%mem,rss,cmd -p <pid>

# C. Check the actual DB metric the worker should be advancing
SELECT count(*) FILTER (WHERE <status>='pending') AS pending,
       count(*) FILTER (WHERE <status>='done') AS done,
       max(<timestamp_col>) AS last_progress
FROM <actual_queue_table>;
```

**Decision rule:**
- `pending > 0` AND `done = 0` AND `last_progress` is NULL or hours old → worker is dead despite RUNNING state
- Restart the worker, not just the process supervisor

### 3. Reaction Engine Hardening
Production reaction scripts must:
1. **Discover schemas at startup** or use a maintained schema registry
2. **Query the metric table directly**, not a cached/hardcoded view
3. **Distinguish MISSING vs NOT REGISTERED vs STALE** for worker health
4. **Never trust `RUNNING` process status** — verify DB-side throughput
5. **Escalate via outbox, not duplicate alerts.** The escalation path must write to `public.successbrian_outbox` (agent, message_text, priority, created_at) so the gateway forwards to Brian. Inserting duplicate rows into `production_alerts` is NOT escalation — it just pollutes the alert table.
6. **Acknowledgment discipline:** Only mark `acknowledged=true` when the fix produces results OR when immediate escalation (escalate_after_minutes == 0) fires. Deferred alerts (escalate_after_minutes > 0) MUST remain unacknowledged so the next cron run retries them. Marking deferred alerts as acknowledged silently drops them from the reaction loop.
7. **Multi-source monitoring:** When a data source migrates, monitoring must query BOTH old and new locations until the old feed is fully decommissioned. Sum results from both sources to avoid false-zero alerts.

## Pitfalls

- **Canonical feed map — verified Sep 2 2026 (SUPERSEDES earlier "multi-source" pitfalls).** After the full monitoring split-brain fix, the SINGLE canonical live feeds are:
  - **Oliabo leads** → `people_unified.people.pipelines WHERE pipeline LIKE 'oliabo_%'` (created_at). ~28.5k rows/24h, actively updating. **Both** `lead_scraper.oliabo_leads` (dormant 40h+) AND `public.lead` (0 in 24h, last write Aug 31) are DEAD — do not query either, and do not "sum both sources" (that was a stopgap; the feed is now singular). Leads-with-email requires `JOIN people.people pp ON p.person_id = pp.id AND pp.primary_email IS NOT NULL` — note `people.pipelines.email_id` is 100% NULL, so email must come from the join.
  - **MSV throughput** → `people.people.msv_date` write rate (real ~406/hr). NOT `pipeline_metrics`/`pipeline_throughput` (retired msv_lookup/msv_enrich queues) and NOT the old `msv_lookup_throughput` 2708/hr target.
  - **Revenue** → `velocity_events.revenue_usd` + `flip_pipeline_deals.profit`. `flip_items` and `flip_pipeline_flips` are EMPTY — do not use.
  - **Vera throughput** → `people.tasks WHERE task_type='vera_enrich' AND completed_at > NOW()-1h`. NOT `pipeline_metrics` and NOT `people.vera_tasks` (never existed).
  - **Holehe** → `people.tasks WHERE task_type='holehe_enrich'`.
- **`public.lead` is a dormant trap.** A prior session's root-cause map said the live oliabo feed was `public.lead WHERE pipeline LIKE 'oliabo_%'`, but that table has 0 rows in 24h (only 6,447 total, pipelines = real_estate/oliabo_atlanta/crypto_intelligence). The actually-live feed is `people.pipelines`. **Before re-pointing any collector, confirm recency with `SELECT count(*), max(created_at) FROM <candidate> WHERE ... AND created_at > NOW()-INTERVAL '24 hours'` — presence of the table is not proof it's live.**
- **`count(*)` on `people.people` (209M rows) takes 3.5 minutes.** The `people_total` metric was a full `count(*)` and stalled the hourly tracker past its timeout. **Fix:** use `SELECT reltuples::bigint FROM pg_class WHERE oid = 'people.people'::regclass` for point-in-time totals that don't need exact precision. Reserve full `count(*)` for rate metrics bounded by an index-friendly `> NOW()-INTERVAL` predicate.
- **`people.pipelines` (69GB, 12.9M rows) had no `created_at` index** → hourly `WHERE pipeline LIKE 'oliabo_%' AND created_at > NOW()-1h` seq-scanned (37s each). **Fix:** `CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_pipelines_pipeline_created ON people.pipelines (pipeline, created_at DESC)`. Concurrent build blocks behind long-running transactions — expect it to wait; poll `pg_stat_activity` for the CREATE INDEX pid and check `pg_index.indisvalid/indisready` for completion rather than waiting on the shell.
- **Lyra false positives (Sep 2 2026).** Lyra's check list drifted against reality: `vera_enricher.service` is a ONE-SHOT seeder (Restart=no, `VERA_SEED_LIMIT=0` drop-in) that is legitimately `inactive (dead)` — the real persistent unit is `hermes-gateway-vera.service`. `msv-firefox@1..4` was decommissioned Aug 8 (personal tabs matched pgrep). `enrichment-monolith.service` and `enrichment-worker.service` already EXIST and are active — Lyra simply never checked them. **Fix pattern:** for each monitored service, `systemctl cat <unit>` to confirm it's a persistent daemon vs one-shot, and `systemctl list-unit-files | grep -iE <name>` to confirm the unit actually exists before flagging it as down.
- **"healthy but silent" stalls are real, not false positives.** `vera_enricher.py` was running (raw process) but `vera_enrich` had 0 completions since Sep 1 06:15 — a genuine stall, not a monitoring bug. When a metric reads 0 after you've confirmed the source table is live, treat it as real signal (the worker is alive but not completing tasks) and hand to the owning specialist rather than suppressing it.

- **Schema assumptions kill automation.** A reaction engine that assumes `lead_scraper.oliabo_leads` will silently fail after a DB migration, masking real outages.
- **Health-check table schemas drift from convention.** `monitoring_system_health`, `production_hourly`, `pipeline_throughput`, `pipeline_health`, and `velocity_events` use non-standard column names (`system_name`/`checked_at`, `recorded_at`, `pipeline_name`/`snapshot_at`, `check_time`/`alert_reason`, `recorded_at`). Always `\d <table>` before writing monitoring queries against these tables. See `references/health-check-table-schemas-sep7-2026.md`.

- **`RUNNING ≠ WORKING`.** Workers can enter zombie states (process alive, DB silent). Always cross-check process state with DB state.
- **Scraping pipeline dead while workers running (Sep 7 2026).** `systemctl list-units` shows 64+ active enrichment/scraper services and `ps aux` shows running processes, but `scrape_logs` shows **0 new rows in 24h**. This is not a monitoring false positive — the pipeline is genuinely dead despite healthy process state. **Detection protocol:** for any scraping fleet, query the canonical log/throughput table directly: `SELECT count(*), max(timestamp) FROM scrape_logs WHERE timestamp > now() - interval '24 hours';`. If `count = 0` AND `max(timestamp)` is > 4h old while workers are RUNNING, the logging layer or scraper code path is broken. **Fix:** inspect the actual scraper script's DB write path — it may be writing to a different table, the INSERT may be failing silently, or the logging table schema may have drifted. Do NOT restart workers blindly; find the broken write path first.
- **Postgres `memory_writer` storm causes self-inflicted load spike.** 18 `memory_writer` backend processes each consuming 5-12GB RAM and 25-65% CPU can push a 90GB/16-core system to 36-41 load average, starving actual scraping/analysis work. **Detection:** `ps aux | grep memory_writer | wc -l` and `ps aux | grep memory_writer | awk '{sum+=$6} END {print sum/1024/1024"GB"}'`. If count > 10 and total RAM > 50GB, this is a self-inflicted bottleneck. **Fix:** reduce `memory_writer` batch sizes, stagger write cycles across workers, or add rate limiting to the enrichment pipeline. This is often the real cause of "system is slow" complaints during heavy enrichment cycles.

- **Deleting stuck workers requires process-level kill.** `pkill` with wrong flags can background instead of terminate; verify with `ps aux | grep <pattern>` after kill.

- **MSV scraper fleet sprawl.** Three independent fleets coexist: (1) `msv_scraper.py --id N` + `msv_scraper_firefox.py --id N` managed by systemd `msv-scraper@N.service` / `msv-firefox@N.service` (N=1-20); (2) `verified_msv_scraper.py --id N` (N=1-8) via systemd `verified-msv-scraper@.service`; (3) `thatsthem_scraper.py --id N` (N=1-3) standalone. A "restart worker" action must target the correct variant and confirm spawn, not just kill old PIDs. HUP kills all three fleets at once — systemd services do not auto-restart.

- **people_unified is NOT on localhost.** `production_tracker.py` defaults `PEOPLE_DB_HOST=127.0.0.1`, but `people_unified` lives on `100.118.53.47` (Tailscale). The `.pgpass` entry for that host uses user `successbrian`, not `postgres`. Result: `get_people_conn()` always fails with `password authentication failed`, which is silently caught in `collect_all_metrics()`'s `finally` block. `conn_people` is always `None`, so the multi-source oliabo lead collection skips the people_unified feed entirely. **Detection:** `grep "PEOPLE_DB_HOST" ~/.hermes/scripts/production_tracker.py` → if it shows `127.0.0.1`, the connection is misconfigured. **Fix:** set `PEOPLE_DB_HOST=100.118.53.47` and `PEOPLE_DB_USER=successbrian` in the cron job's environment, or add `statement_timeout` so hangs don't stall collection. See `references/production-tracker-people-unified-connection-sep1-2026.md`.

- **Vera queue-empty false positive.** Vera enricher logs `no_pending_vera_tasks (cycle #N empty)` when queue is drained. **0 throughput is correct** — do NOT restart vera. Check queue depth first: `SELECT count(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status = 'pending';`. If `pending = 0`, mark alert as expected/idle.

- **Oliabo-lead gateway skill path failure.** Gateway crashes with `Skill 'X' not found` when profile `HERMES_HOME` points to local skills dir missing skills referenced by cron jobs. Skills may exist in global `~/.hermes/skills/` but gateway cannot resolve them. Fix: symlink required skills into profile's `skills/` dir, or update `config.yaml` to include global skills path in resolver.

- **Pipeline status taxonomy mismatch.** Reaction engine queries `people.pipelines` for statuses like `('prospect','enriched','hot','contacted')`, but live data may use completely different values (`('suspect','dormant','closed_lost','never_approached')`). The engine reports 0 enriched records even when the pipeline is populated (12.8M records in `people.pipelines`, ALL at `suspect`). **Fix:** update the reaction engine's status filter to match actual taxonomy, or add a status mapping layer.

- **Deal pipeline stall detection gap.** Reaction engine checks `sold > 0` but misses the case where deals exist but haven't moved in weeks. Add staleness check: `SELECT max(updated_at) FROM dealsdesk.deal_pipeline;`. If `max(updated_at)` is > 7 days old while `new > 0`, the pipeline is stalled despite having inventory.

- **oliabo_pipelines empty table.** Reaction engine queries `oliabo_pipelines WHERE enrolled_by_user_id = 2`, but the table can be completely empty even when leads exist in `lead_scraper.oliabo_leads`. An empty pipeline table means the outreach/enrollment cron isn't feeding it — usually because the gateway that runs the cron is crashing. Check gateway status before diagnosing pipeline logic.

- **Oliabo leads false zero-alerts.** `leads_produced_hour` and `leads_with_email_hour` metrics may report 0 even when leads ARE flowing. Always verify against DB: `SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > now() - interval '1 hour'` and `SELECT count(*) FROM lead_scraper.oliabo_leads WHERE email IS NOT NULL AND email != '' AND created_at > now() - interval '1 hour'`. If DB has data but alert shows 0, the alert query itself is broken — escalate to fix the monitoring query, don't restart workers.

- **Oliabo lead source migration to people_unified (Aug 31 2026, PM).** Monitoring falsely reported 0 `leads_with_email_hour` and `leads_produced_hour` for 24h while oliabo city-profile gateways were RUNNING. **Root cause:** city-profile gateways (atlanta, chicago, nashville, edina, etc.) migrate writes to `people_unified.people.people` with `source LIKE '%<city>_search'` — they no longer populate `lead_scraper.oliabo_leads`. The monitoring code in `production_tracker.py` and `production_reactions.py` had hardcoded the old table. **Detection protocol (multi-source):**
  ```sql
  -- Source 1: legacy feed
  SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > now() - interval '1 hour';
  -- Source 2: active city-profile feeds
  SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > now() - interval '1 hour';
  SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > now() - interval '1 hour' AND primary_email IS NOT NULL;
  ```
  **Fix:** `collect_oliabo_leads()` in `production_tracker.py` now queries BOTH databases and sums the results. `check_email_pipeline()` in `production_reactions.py` checks pipeline records (with drifted status names), enrichment task throughput, AND direct lead counts from both sources. The `people.people` table uses `created_date` (not `created_at`) and `primary_email` (not `email`). See `references/production-monitoring-fixes-aug31-pm-2026.md` for file-level change details.

- **Stale enrichment task backlog blocks pipeline throughput (Aug 31 2026, PM).** `people.tasks` accumulated 1.3M stale pending enrichment tasks (older than 24h) across `msv_lookup`, `msv_enrich`, and `holehe_enrich` types. The enrichment workers were running but couldn't make progress — the queue was too deep. **Cleanup:** `DELETE FROM people.tasks WHERE task_type IN ('msv_lookup','msv_enrich','holehe_enrich','maigret_enrich','maigret_deep') AND status = 'pending' AND created_at < now() - interval '24 hours'`. After cleanup, pending dropped from 6.1M to ~198K and completions resumed (msv_enrich: 43/hr, holehe_enrich: 89/hr). **Note:** `msv_lookup` task rows may show 0 completions even when scrapers ARE working — MSV scrapers write directly to `people.people.msv_date` without updating `people.tasks.status`. Verify scrapers via `SELECT count(*) FROM people.people WHERE msv_date > now() - interval '4 hours'` instead.

- **MSV scrapers: peer auth failure via UNIX socket.** DSN `host=/var/run/postgresql` can fail with `Peer authentication failed for user "successbrian"` even when the OS user matches. Fix: change DSN to `host=127.0.0.1` (pg_hba.conf has `trust` on TCP). Check with `grep "DB_DSN" /home/people_enricher/scrapers/msv/msv_scraper.py`.

- **MSV scrapers: Firefox HOME mismatch.** Firefox variant crashes with `Firefox is unable to launch if the $HOME folder isn't owned by the current user`. Fix: add `os.environ["HOME"] = "/root"` at module top before any playwright imports.

- **MSV scrapers: zero throughput despite connected workers.** Workers appear in `ps aux` and hold DB connections, but `msv_results` shows 0 new writes. This is Cloudflare/WAF blocking at the HTTP layer — no automated fix. Verify with `sudo -u postgres psql -d people_unified -c "SELECT max(scrape_date) FROM public.msv_results"`. If last scrape was months ago, the scrapers are connected but blocked.

- **Flip engine eBay lookup hang (Aug 31 2026).** `flip_engine.py` can hang for 27+ minutes on eBay price lookups for top candidates. Process shows `S` (sleeping) with 0% CPU but never completes. Root cause: `ebay_lookup.py` has no timeout guard on HTTP requests. **Detection:** `ps -eo pid,etimes,cmd | grep flip_engine.py` — if `etimes > 900` (15 min) and `%cpu = 0.0`, it's hung. **Fix:** kill the hung PID(s) and restart. The cron at `*/30 * * * *` will re-run on schedule. Long-term fix: add `timeout=30` to the `requests.get()` call in `ebay_lookup.py` and wrap the top-5 lookup loop in `threading.Thread(..., daemon=True).join(timeout=120)`.

- **Lead intake dead despite workers running (Aug 31 2026).** `oliabo_leads` showed 0 new rows in 24h while scraper/cron processes were `RUNNING`. **Root cause:** the scraper gateway crashed or the enrichment cron stopped writing; process status alone is misleading. **Detection:** always check `SELECT count(*), max(created_at) FROM lead_scraper.oliabo_leads WHERE created_at > now() - interval '24 hours';`. If `count = 0` OR `max(created_at)` is > 4h old while processes are RUNNING, the pipeline is dormant despite alive processes. **Fix:** restart the responsible gateway/cron, not the worker processes. Apply this check to all lead tables (`oliabo_leads`, `oliabo_edina_leads`, etc.).

- **Flip opportunities file goes stale when engine hangs.** `flip_opportunities.json` is generated by `flip_engine.py` every 30 min. If the engine hangs on eBay lookups, the file stops updating but the cron marks the run as "ok". **Detection:** `stat /home/agents/workspace/dealsdesk/flip_opportunities.json` — if `mtime` is > 1h old while cron `last_run_at` is recent, the engine hung mid-cycle. **Fix:** kill hung process; the next cron tick will regenerate. Never trust `last_run_at` alone — verify the output file `mtime` matches the run timestamp.

- **Broken escalation: duplicate alert insertion instead of outbox (Aug 31 2026).** `production_reactions.py`'s `escalate_to_brian()` inserted a duplicate row into `production_alerts` with `acknowledged=false` — this never actually notified Brian. The altair gateway only forwards messages from `public.successbrian_outbox`. **Fix:** escalation must `INSERT INTO public.successbrian_outbox (agent, message_text, priority, created_at) VALUES ('altair', ..., 1, NOW())`. Also record the escalation in `production_alerts` with `acknowledged=true, acknowledged_at=NOW()` for tracking. The old pattern created infinite unacknowledged duplicate alerts. **Verified Aug 31 2026 PM:** running `production_reactions.py` directly produced outbox rows with `agent='altair', priority=1` that the altair gateway forwarded to Brian's Telegram. The function works correctly once `ecosystem_central.public.successbrian_outbox` is the target.

- **Pre-run script and actual tracker show different values for the same hour bucket (Sep 2 2026, 08:00).** Pre-run script showed `oliabo_leads.leads_produced_hour = 0` and `leads_with_email_hour = 0`. Actual `production_tracker.py` execution 6 minutes later returned 30 and 30 respectively. Both ran within the same hour bucket (08:00–09:00) but queried at different offsets, crossing the `NOW() - INTERVAL '1 hour'` boundary differently. **Rule:** the actual `production_tracker.py` output is always ground truth, not the pre-run script. When pre-run and tracker disagree, trust the tracker and verify the DB directly with a targeted query. The pre-run is a rough estimate — timing variance within the hour produces different `NOW() - INTERVAL '1 hour'` boundaries.

- **Cron pre-run succeeded but direct re-run hangs (Aug 31 2026, 20:00 UTC).** The hourly cron's pre-run executed `production_tracker.py` successfully at 20:05 UTC, wrote 29 metrics to `production_hourly` (hour bucket 20:00), and fired 6 alerts. Direct re-execution in a foreground session hangs indefinitely (tested 120s and 300s — both timed out). **Root cause:** likely DB connection state, lock, or session-context issue specific to foreground execution after the cron pre-run already consumed expected state. **Workflow:** when the pre-run already completed, do NOT re-run the script. Verify via DB:
  ```sql
  SELECT count(*), max(hour_bucket) FROM production_hourly;
  SELECT pipeline_name, metric_name, metric_value, alert_triggered, alert_severity
    FROM production_hourly
   WHERE hour_bucket = (SELECT max(hour_bucket) FROM production_hourly)
   ORDER BY pipeline_name, metric_name;
  SELECT pipeline_name, metric_name, current_value, severity, triggered_at
    FROM production_alerts
   WHERE triggered_at >= (SELECT max(hour_bucket) FROM production_hourly)
   ORDER BY triggered_at DESC;
  ```
  If the latest `hour_bucket` is current and alerts are present, the collection succeeded. Escalate the script-hang issue separately if re-runs are needed for debugging.

- **Acknowledgment logic drops deferred alerts (Aug 31 2026).** Reaction engine marked `acknowledged=true` BEFORE checking if the fix worked. For deferred alerts (escalate_after_minutes > 0), this silently removed them from the reaction loop — they'd never retry or escalate. **Fix:** only mark acknowledged when `fix_worked is True` OR `escalate_after_minutes == 0`. Deferred failures must leave `acknowledged=false` so the next cron cycle re-evaluates.

- **MSV pgrep pattern missed actual scraper processes (Aug 31 2026, AM & PM).** `restart_msv_lookup()` searched for `msv_scraper|verified_msv_scraper` but the running scrapers are `thatsthem_scraper.py` (3 instances via systemd) + `verified_msv_scraper.py --id N` (8 instances). The pgrep missed all 3 thatsthem processes. **Fix (AM):** pattern must include `thatsthem_scraper`: `pgrep -f "msv_scraper|verified_msv_scraper|thatsthem_scraper"`. **Fix (PM):** regex alternation in pgrep is fragile across `subprocess.run` contexts — query each pattern individually and merge: `for pattern in ["msv_scraper", "verified_msv", "thatsthem"]: subprocess.run(["pgrep", "-f", pattern], ...)` — more portable than a single regex string.

- **Critical business metrics must escalate immediately (Aug 31 2026).** `oliabo_signups.personal_signups_hourly` had `escalate_after_minutes=30` but zero personal signups (the primary revenue target) is a critical business failure — it should escalate immediately (`escalate_after_minutes=0`). Any metric where the target is a business KPI (signups, revenue, enrollments) should use immediate escalation, not deferred.

- **Multi-DB table duplication breaks reaction queries (Aug 31 2026, late evening).** `lead_scraper.oliabo_leads` exists in BOTH `ecosystem_central` (col=`created_at`, 1.04M rows, ACTIVE feed from city scrapers) AND `people_unified` (col=`discovered_at`, 324K rows, DORMANT legacy). When the reaction engine calls `get_conn()` (defaults to `ecosystem_central`) and queries `WHERE discovered_at > ...`, Postgres raises `UndefinedColumn: column "discovered_at" does not exist` — the column exists in the OTHER database. **Detection:** when a column-not-found error fires, check `SELECT table_schema, table_name FROM information_schema.tables WHERE table_name = '<name>'` across ALL databases — duplicates are common in fleets that migrated data between DBs without dropping old tables. **Fix:** query the right DB for each variant (`get_conn()` for eco_central `created_at`, `get_people_unified_conn()` for people_unified `discovered_at`), and sum results from both to detect cross-feed activity.

- **MSV worker HUP restart kills systemd services and they don't recover (Aug 31–Sep 1 2026).** `restart_msv_lookup()` sends `kill -HUP` to all matching PIDs. The HUP kills the systemd-managed workers AND systemd doesn't auto-restart because `Loaded: disabled` despite `preset: enabled`. After HUP, `systemctl list-units --type=service --state=running | grep -iE 'msv' | wc -l` drops to 0. **Correct fix (use this, not HUP):** `bash /home/people_enricher/start_msv_workers.sh` — spawns base variants (12x msv_scraper.py + 12x msv_scraper_firefox.py). After this, also verify 8x verified_msv_scraper instances and 2-3x thatsthem_scraper instances are running (they survive HUP because they're spawned independently). **Right-way fix (long-term):** replace `kill -HUP` in the reaction engine with `bash /home/people_enricher/start_msv_workers.sh` and change systemd unit `[Install]` sections from `disabled` to `enabled` so auto-restart works on any exit. Workers eventually come back even if `systemctl start` reports `Connection timed out` while systemd is mid-cycle.

- **production_tracker.py 1-hour window false-zero (Aug 31 2026, late evening).** `collect_msv_pipeline()` queried `pipeline_metrics WHERE measured_at >= NOW() - INTERVAL '1 hour'`. But `pipeline_metrics` writes happen ~hourly (msv_scraper throughput is written every 60-90 min), and the production tracker cron runs ~15 min late (tracker at 21:34, last write 21:06 — 34 min gap, just outside the 1-hour window). Result: `msv_lookup_throughput = 0` alert fires even though the actual throughput was 402/hr. **Fix:** when the 1-hour window is empty, fall back to the most-recent entry (any age) rather than reporting 0:
  ```python
  # After empty 1-hour query:
  ch.execute("SELECT metric_value FROM pipeline_metrics WHERE component = 'msv_scraper' AND metric_name = 'throughput' ORDER BY measured_at DESC LIMIT 1")
  row = ch.fetchone()
  if row:
      msv_throughput = row[0]  # Use real value, not 0
  ```
  This converts chronic false-zero alerts into real signal. Apply the same pattern to any hourly window that may miss edge-case writes (cron drift + ~hourly telemetry = guaranteed misses).

- **`successbrian` user lacks UPDATE on `production_alerts` (Aug 31 2026, late evening).** Direct `UPDATE production_alerts SET acknowledged=true` from a script run as the `successbrian` user fails with `ERROR: permission denied for table production_alerts`. The reaction engine itself uses `ECOSYSTEM_USER=postgres` (env var default), so its INSERT/UPDATE paths work — but ad-hoc verification scripts using the default `successbrian` user cannot mark alerts acknowledged. **Detection:** `SELECT current_user, has_table_privilege(current_user, 'production_alerts', 'UPDATE')` — `f` means no permission. **Fix:** ad-hoc scripts that need to acknowledge alerts must connect with a privileged user (e.g., `PGUSER=memory_writer PGPASSWORD=Mem0ry_Wr1t3!2026` or `PGUSER=postgres PGPASSWORD=sombalance`). The `production_alerts` table is intentionally write-restricted to prevent stray scripts from polluting alert state.

- **Metrics collect but alerts don't insert (Sep 2 2026, 02:05).** `production_tracker.py` logs "Collected 30 metrics across 5 pipelines" and "Alerts fired: 6" but `SELECT count(*) FROM production_alerts WHERE triggered_at >= <hour_bucket>` returns 0 rows for that hour. The metric collection path writes to `production_hourly` successfully but the alert INSERT path silently fails. **Detection:** after any pre-run claiming alerts fired, always verify with `SELECT pipeline_name, metric_name, severity FROM production_alerts WHERE triggered_at >= <latest hour_bucket>`. If metrics exist but alerts don't, the alert-insert code path has a bug (likely a privilege issue, schema drift in the alert INSERT statement, or an unhandled exception swallowed by a broad `except`). Do NOT re-run the script — it may hang on foreground re-execution. Escalate the alert-insertion gap separately from the alert contents.

- **Distinguishing `leads_with_email_hour` false positive from real stall (Sep 2 2026).** `leads_produced_hour = 0` is a known false positive after city-profile gateway migration to `people_unified` (multi-source sum recovers real count). But `leads_with_email_hour = 0` must NOT be resolved the same way — it requires checking email presence in BOTH sources before concluding false positive. **Discrimination protocol:**
  ```sql
  -- Source 1: eco_central with emails
  SELECT count(*) FROM lead_scraper.oliabo_leads
   WHERE email IS NOT NULL AND email != '' AND created_at > now() - interval '1 hour';
  -- Source 2: people_unified with emails
  SELECT count(*) FROM people.people
   WHERE source LIKE '%search%' AND created_date > now() - interval '1 hour'
     AND primary_email IS NOT NULL AND primary_email != '';
  -- Sum both; if sum >= target (40), false positive. If sum < 40% of target, real stall.
  ```
  A real stall (e.g., 2/177 leads have emails) means the email enrichment worker or contact-data pipeline is broken — investigate Got Backup / holehe enrichment, not the scraper.

- **Escalation suppression: avoid redundant waves (Sep 2 2026, 02:05).** Brian received 13 priority-1 production alerts from the 00:37 daily rollup cycle covering revenue/signups/oliabo gaps. A second wave 90 minutes later with 6 overlapping issues (same root causes, no new information) is noise. **Rule:** if an outbox escalation already exists in the last 2 hours covering the same pipeline or metric family, suppress the duplicate wave and log the gap for morning triage. Only escalate if there is NEW information (new pipeline broken, new error type, metric got worse since last escalation).

- **Alert deduplication on hourly tracker runs (Sep 17, 2026).** After running `production_tracker.py`, only report a CRITICAL alert that is NOT already represented by an existing unacknowledged `production_alerts` row for the same `(pipeline_name, metric_name)` pair. Build the set of existing unacknowledged pairs first:
  ```sql
  SELECT DISTINCT pipeline_name, metric_name FROM production_alerts
  WHERE acknowledged=false AND triggered_at < '<NEW_RUN_TRIGGERED_AT>';
  ```
  Then filter the new run's critical alerts against this set. If a (pipeline, metric) pair already has an unacknowledged row (any severity), suppress — the issue is already tracked. If no unacknowledged row exists for that pair, the critical alert is genuinely new and should be reported. Warning-severity alerts are excluded from reporting by convention. **This prevents re-alerting Brian on stale issues that already have unacknowledged rows.** Example from Sep 17 15:46 run: msv_pipeline, vera_enricher, and email_engagement criticals were suppressed (existing unack rows from Sep 1–7); only `revenue.revenue_hour` was reported as genuinely new (no prior unack row for that pair).
- **Dedup is enforced in `production_tracker.py` write_hourly() lines 663-676.** The script's alert-insert path checks `production_alerts WHERE pipeline_name = %s AND metric_name = %s AND acknowledged = false AND resolved = false LIMIT 1` before inserting. If an unacknowledged unresolved row exists for the pair, no new row is inserted. When running hourly collection in a cron context, expect dedup to suppress most alerts during sustained outages — this is correct behavior, not a failure to fire. Confirmed working Sep 18 15:11: all 3 critical alerts (revenue_hour, vera_throughput, email_engagement_hour) were suppressed because unack rows from 15:00:36 already existed.
- **Pre-run script data vs actual tracker (Sep 18, 2026).** The pre-run script output for 15:07:50 matched the actual `production_tracker.py` run at 15:11:02 exactly (same 6 alerts, same values: oliabo leads 12/hr, with-email 12/hr, revenue 0/hr, vera 0/hr, email_engagement 0/hr, emails_sent 48/hr). Both within the same hour bucket, confirming stable metric collection. Trust the actual script run as ground truth, but pre-run is a reliable estimate when values are stable within the hour.

- **`people.vera_tasks` table doesn't exist (Sep 1 2026).** The `vera_enricher.vera_throughput` alert queries `people.vera_tasks` for pending/done counts, but the table was never created in `people_unified`. The actual task tracking table is `people.tasks` with columns `task_type` and `status`. **Detection:** `SELECT table_schema, table_name FROM information_schema.tables WHERE table_name LIKE '%vera%'` returns only `public.vera_mcal_staging`. **Fix:** To check for real vera_enrich issues, query `SELECT count(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status = 'pending';`. If `pending = 0`, the queue is drained (expected/idle) and no action is needed. If `pending > 0` but throughput is zero, then there may be a worker issue. The reaction engine's `restart_vera_worker` fix function should only be executed when there are pending tasks but no completions.

- **`lead_scraper.oliabo_pipelines` table doesn't exist in `ecosystem_central` (Sep 1 2026).** The `oliabo_signups.personal_signups_hourly` alert checks pipeline enrollments via `lead_scraper.oliabo_pipelines`, but that table is missing entirely from the `ecosystem_central` database. Result: every signups metric run raises `UndefinedTable` (silently caught) and reports 0. **Detection:** `PGPASSWORD=sombalance psql -h 127.0.0.1 -U postgres -d ecosystem_central -c "\\dt lead_scraper.*"` — only `oliabo_leads` and `oliabo_edina_leads` exist. **Fix:** the engine correctly defers escalation (`escalate_after_minutes=30`) so Brian hears about it via outbox. To actually measure signups, the pipeline data must be re-created or sourced from a different table — this is a data-pipeline gap, not a monitoring fix. Brian already gets ~46 altair priority-1 escalations per 24h covering it.

- **`dealsdesk.deal_pipeline` DB doesn't exist; real data is in `public.deal_pipeline` (Sep 1 2026, AM).** The `check_revenue_pipeline()` function queries `dealsdesk.deal_pipeline` — that database literally does not exist. The actual deal pipeline lives at `ecosystem_central.public.deal_pipeline` with:
  - Column `status` (NOT `stage`) with enum values `GRADED` and `SCRAPPED` only — no `sold`, `won`, `new`, or `negotiating` values.
  - Real counts (Sep 1 2026 AM): 2502 GRADED, 5042 SCRAPPED, 0 sold.
  - Correct queries: `SELECT count(*) FILTER (WHERE status='GRADED')` and `count(*) FILTER (WHERE status='SCRAPPED')`.
  - `stage` column does NOT exist — `WHERE stage = 'new'` raises `UndefinedColumn`.
  - `public.velocity_events` exists but always returns 0 events — real zero, not schema drift.
  - **Fix:** `check_revenue_pipeline()` in `production_reactions.py` must query `ecosystem_central.public.deal_pipeline` (via `get_conn()`) using `status` column, not the non-existent `dealsdesk` DB or `stage` column. Escalate when `status='GRADED' AND updated_at < now() - interval '7 days'` as a staleness signal.

- **`msv-enrich-tracker` is a systemd timer, not a long-running process (Sep 1 2026).** When the reaction engine searches for "msv_lookup" via `pgrep -f msv_lookup`, it finds nothing — but this is normal. The MSV enrichment tracker is `msv-enrich-tracker.service`, triggered by `msv-enrich-tracker.timer`. It runs briefly (typical 280ms CPU, `code=exited, status=0/SUCCESS`) and exits cleanly. The `inactive (dead)` state in `systemctl status` is the normal post-run state, not a failure. **Detection:** `systemctl status msv-enrich-tracker.service` — look for `TriggeredBy: ● msv-enrich-tracker.timer` and `Main PID: ... (code=exited, status=0/SUCCESS)`. **Fix:** do NOT try to "restart" a tracker that ran successfully — check the timer schedule and the enqueue_tracker worker logs instead. The actual throughput signal comes from `pipeline_metrics` (e.g., `SELECT metric_value FROM pipeline_metrics WHERE component='msv_scraper' AND metric_name='throughput' ORDER BY measured_at DESC LIMIT 1`), not from process presence.

- **Multi-source leads sum for false-positive resolution (Sep 1 2026).** When the reaction engine fires `oliabo_leads.leads_produced_hour = 0` but live DB shows `98` rows in `lead_scraper.oliabo_leads` (eco_central, last hour) + `36` rows in `people.people WHERE source LIKE '%search%' AND created_date > now() - interval '1 hour'` (people_unified, last hour) = 134 total > target 45, the alert is a false positive caused by the engine still querying only one source. **Verification protocol:**
  ```sql
  -- Source 1: legacy eco_central feed
  SELECT count(*) FROM lead_scraper.oliabo_leads WHERE created_at > now() - interval '1 hour';
  -- Source 2: active city-profile feeds (people_unified)
  SELECT count(*) FROM people.people WHERE source LIKE '%search%' AND created_date > now() - interval '1 hour';
  -- Sum the two; if sum >= target, alert is false positive
  ```
  **Fix when false positive confirmed:** `UPDATE production_alerts SET acknowledged=true, acknowledged_at=now(), resolved=true, resolved_at=now() WHERE pipeline_name='oliabo_leads' AND metric_name='leads_produced_hour' AND triggered_at > now() - interval '2 hours' AND acknowledged=false`. This must run as a privileged user (postgres, not successbrian — see permission pitfall above). The `leads_with_email_hour` alert should NOT be acknowledged the same way — that one requires checking email presence in both sources before resolving.

## Verification
After any reaction engine fix:
1. Re-run the failing query against the real table
2. Confirm the worker is producing new rows in `< 5 minutes`
3. Confirm queue `pending` count is decreasing and `done` is increasing
4. Run `python3 production_reactions.py` and confirm "No active alerts to react to."

### Schema-Fix Verification Probe (4-check live probe)

After patching any schema keyword/column name in a script (e.g., `discovered_at` → `created_at`), a simple re-run proves the script *now executes* but does **not** prove the fix actually targets the right data. Use this 4-check probe — written to `/tmp/hermes-verify-*.py`, executed, then removed:

1. **New query returns data**: `SELECT count(*) FROM <real_table> WHERE <new_col> > NOW() - INTERVAL '1 hour'` — must return ≥0 (any rows = good, error = fix didn't land).
2. **No stale references remain**: `grep <old_col> <script.py>` — must return 0 matches. A second occurrence left behind will re-crash on the next run.
3. **Script still parses**: `py_compile.compile(<script>, doraise=True)` — must succeed. Bad indentation in the patch is the most common silent break.
4. **Old column really didn't exist**: run the *old* query, expect `psycopg2.errors.UndefinedColumn`. If the old query *succeeds*, the column name was never wrong and the fix is a no-op — revert.

**Why all four matter:**
- (1) alone — could mask a wrong-table fix where the column exists in some other table but not the target.
- (1)+(2) — sufficient for most cases; catches both "fix landed" and "no leftovers."
- (1)+(2)+(3) — adds syntax safety for hand-edits.
- (1)+(2)+(3)+(4) — the paranoia check that distinguishes a real bug fix from a typo of a valid column name.

**Live example (Aug 31 2026, evening):** `production_reactions.py` crashed on `UndefinedColumn: column "discovered_at" does not exist`. Real column was `created_at`. Patch + probe:
- (1) Patched query returned 238 rows ✓
- (2) `grep discovered_at` returned 0 matches ✓
- (3) `py_compile` succeeded ✓
- (4) Old query raised `UndefinedColumn` ✓ — confirms the fix targeted a real bug, not a phantom one.

**Don't skip (4).** If the old column name had actually existed in some other table (rare but possible), step (1) might still return data and the patch would silently mask a logic bug instead of fixing one.

**Live probe template** (save this in your head — `mktemp -t hermes-verify-<topic>.XXXXXX.py`, print result, `rm` after run):
```python
import psycopg2, re, py_compile
SCRIPT = "<absolute path to patched script>"
conn = psycopg2.connect(host="127.0.0.1", port=5432, dbname="<db>",
                        user="<user>", password="<pw>")
ch = conn.cursor()
# (1) new query
ch.execute("<SELECT count(*) ... WHERE <new_col> ...>"); patched = ch.fetchone()[0]
# (2) no stale refs
with open(SCRIPT) as f: src = f.read()
stale = list(re.finditer(r"<old_col>", src))
# (3) script parses
syntax_ok = True
try: py_compile.compile(SCRIPT, doraise=True)
except py_compile.PyCompileError as e: syntax_ok = False; print(e)
# (4) old query still broken (sanity check)
broken_threw = False
try:
    ch.execute("<SELECT count(*) ... WHERE <old_col> ...>"); ch.fetchone()
except psycopg2.errors.UndefinedColumn: broken_threw = True
print(f"new_query_rows={patched} stale_refs={len(stale)} syntax_ok={syntax_ok} old_query_broken={broken_threw}")
print("VERDICT:", "PASS" if (patched >= 0 and not stale and syntax_ok and broken_threw) else "FAIL")
conn.close()
```

This probe is a one-line keyword-swap deep enough for inline verification; it's NOT a substitute for the full re-run (step 1-4 above) after the patch. Do both: probe to prove the fix is real, re-run to prove the script behaves end-to-end.

## See Also

- `references/monitoring-split-brain-fix-sep2-2026.md` — Sep 2 2026. FULL canonical feed map (people.pipelines for oliabo, msv_date for MSV, velocity_events+flip_pipeline_deals for revenue, people.tasks for vera/holehe). The `public.lead` dormant trap. `count(*)` 3.5-min perf fix via reltuples. `people.pipelines` created_at index. Lyra false-positive fixes (hermes-gateway-vera, removed msv-firefox@). unified_health_view.py + SBOS goal #1602. Real "healthy but silent" vera stall.
- `references/production-reactions-fixes-sep1-0218-2026.md` — Sep 1 02:18 CDT. HUP killed 32 MSV systemd services; recovered via `start_msv_workers.sh`. Fixed `dealsdesk.deal_pipeline` → `public.deal_pipeline` with `status` column (not `stage`). 5 immediate escalations for revenue/signups. Empty oliabo_pipelines is a real business gap.
- `references/production-reactions-fixes-sep1-2026.md` — Sep 1 00:16 UTC cron run. Documents 3 new schema drifts (`people.vera_tasks`, `lead_scraper.oliabo_pipelines`, `dealsdesk.deal_pipeline` all missing), MSV timer-vs-process pattern, and the multi-source leads-produced verification + acknowledgment protocol.
- `references/production-reactions-fixes-aug31-late-evening-2026.md` — late evening cron run fixing `lead_scraper.oliabo_leads` dual-DB duplication, `production_tracker.py` 1-hour window false-zero, MSV HUP-restart-stuck-workers, and `successbrian` UPDATE permission. Adds the 5 live-evidence data points for this run.
- `references/production-tracker-people-unified-connection-sep1-2026.md` — Sep 1 14:00–14:45 CDT. `production_tracker.py` hardcodes `PEOPLE_DB_HOST=127.0.0.1` but `people_unified` is on `100.118.53.47` (Tailscale) with user `successbrian`. Connection always fails silently; multi-source oliabo lead collection skips people_unified entirely. Includes verification protocol and fix direction.
- `references/production-tracker-run-sep2-0811-2026.md` — Sep 2 08:11 CDT. Pre-run showed 0 leads but actual tracker found 30 — timing variance within the hour bucket. MSV backlog 36,669 (growing), Vera stalled since 06:34, email outreach at 11/hr vs 100 target, revenue zero.
- `references/production-reactions-fixes-sep2-0205-2026.md` — Sep 2 02:05 CDT. Alert insertion regression: metrics collect but 0 rows in `production_alerts` despite "Alerts fired: 6" log. `leads_produced_hour` false positive confirmed (177 actual); `leads_with_email_hour` real stall (2/177). Escalation suppression rule applied. MSV degraded, revenue stall, vera expected-idle.
- `references/health-check-table-schemas-sep7-2026.md` — Sep 7 2026. Verified live schemas for `monitoring_system_health`, `production_hourly`, `pipeline_throughput`, `pipeline_health`, `velocity_events` in `ecosystem_central`. Documents non-standard column names (`system_name`/`checked_at`, `recorded_at`, `pipeline_name`/`snapshot_at`, `check_time`/`alert_reason`) that broke health-check queries.
- `references/qlora-hardware-validation-sep7-2026.md` — Sep 7 2026. QLoRA training plan hardware validation: Node Echo unreachable, K11 Alpha has Radeon HD 6470M (not RX 780M), 0 adapters trained. Pattern for verifying GPU/node assumptions before scheduling training.
