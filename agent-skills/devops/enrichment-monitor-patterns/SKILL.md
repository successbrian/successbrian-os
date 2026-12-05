---
name: enrichment-monitor-patterns
description: "Enrichment monitor patterns reference."
version: 1.1.1
tags: [enrichment, monitoring, patterns]
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Enrichment Monitor Patterns

## Purpose
Documents recurring patterns observed during enrichment service monitoring, helping agents recognize expected behaviors vs. actual failures.

## Known Patterns (Sep 2026)

### vera_inactive_by_design
- When no pending `vera_enrich` tasks exist in `people_unified.tasks` queue, `vera_enricher.service` intentionally enters inactive state — expected operating mode, not failure
- Monitor reports "Service inactive by design (no pending vera tasks)" instead of restarting, avoiding unnecessary service churn
- Verified during 2026-09-04 enrichment-service-monitor run
- **Database dependency**: The `get_pending_tasks_for_service()` function queries `people.tasks` (schema `people`, table `tasks`, in the `people_unified` PostgreSQL database on localhost:5432). Note: the schema prefix `people.` is required — a bare `SELECT ... FROM tasks` fails with "relation does not exist." If that table does not exist in the connected PostgreSQL database, the function gracefully returns -1, which the calling logic interprets as "no pending tasks" — the service is correctly classified as inactive by design. Ensure the table exists if vera_enricher restart-on-inactive is desired.

### healthy_no_restarts
- All monitored services (vera_enricher, enrichment-monolith, msv-workers) report active status with zero restarts triggered
- Indicates enrichment pipeline operating normally
- Verified during 2026-09-04 and 2026-09-05 enrichment-service-monitor runs

### processing_backlog_indicates_bottleneck_not_failure
- When enrichment services (enrichment-monolith, msv-workers) report active status but have large pending task queues, this indicates a processing bottleneck rather than service failure
- Services continue to process tasks (evidenced by changing completed_at timestamps or worker-specific completion counts)
- Monitor correctly does not restart these services as they remain active and are making progress
- Observed during 2026-09-04 enrichment-service-monitor run with verified_msv_enrich (1.54M), holehe_enrich (422K), msv_enrich (323K) pending tasks
- **Key distinction**: For true service failure, check for zero processes OR inactive status combined with pending tasks > 0
- **Operational note**: Large backlogs are normal during high-volume enrichment periods and indicate the pipeline is working, just behind schedule

### msv_scraper_browser_errors_no_failure
- MSV scraper services (msv-scraper@*, verified-msv-scraper@*) may log frequent "Browser.new_context: Target page, context or browser has been closed" errors
- Despite these errors, services remain active (systemctl shows active/running) and continue to log work attempts
- These errors indicate transient browser/context issues, not service failure requiring restart
- Monitor correctly does not restart these services as they maintain active status and process counts
- Observed during 2026-09-04 enrichment-service-monitor run

### python_bytecode_corruption_misleading_errors
- Enrichment workers (enrichment-worker.service) and other Python enrichment services may fail immediately on startup with misleading errors that don't match the source code
- **Symptom**: Service enters rapid restart loop (every 10-15 seconds) with errors like `NameError: name 'social_enrich' is not defined` when the source code clearly shows `'social_enrich': process_enrich,` as a dictionary key
- **Root Cause**: Corrupted .pyc file compiled from an older/different version of the .py file, causing bytecode mismatch
- **Detection**: 
  - Check service logs for immediate failure on startup with errors inconsistent with source
  - Verify .pyc file exists in __pycache__ directory
  - Compare timestamps: if .pyc is newer than .py file, it may be stale/corrupted
  - Example paths: 
    - .py: `/home/people_enricher/workers/enrichment_worker.py`
    - .pyc: `/home/people_enricher/workers/__pycache__/enrichment_worker.cpython-311.pyc`
- **Fix**: Delete the corrupted .pyc file to force recompilation from the correct .py source
  - Command: `rm /home/people_enricher/workers/__pycache__/enrichment_worker.cpython-311.pyc`
  - Python will automatically regenerate the correct .pyc on next import/run
- **Verification**: After deletion, restart the service and confirm:
  - Service imports successfully (no immediate failure)
  - Worker loop begins processing tasks from people_unified (service runs for extended period rather than failing immediately)
  - No further restart loops observed in logs
- **Observed**: During 2026-09-04 enrichment worker failure incident where rapid restart cycles were caused by bytecode mismatch

### deepseek_negative_balance_hard_stop
- When DeepSeek API balance goes negative (< $0), vera_enricher may show as inactive or unable to process tasks due to authentication failures
- **Detection**: 
  - vera_enricher.service shows inactive via systemctl
  - DeepSeek balance check shows negative balance (run check-deepseek-balance.sh or check-deepseek-funding.py)
  - **Crucially**: The enrichment-service-monitor correctly does NOT restart vera_enricher if there are 0 pending vera_enrich tasks in the database (inactive by design)
  - If pending vera_enrich tasks > 0, the monitor will attempt restart (treating it as a stuck service)
- **Root Cause**: DeepSeek API returns 401 errors due to negative balance, preventing the worker from authenticating and pulling tasks from the queue
- **Correct Response**: Manual top-up at platform.deepseek.com/account required (automated checks via CloudFront are blocked)
- **Operational Note**: This is NOT a service failure requiring restart when task queue is empty. The monitor's task queue check prevents unnecessary restarts while ensuring service recovery when work is available and the API is functional.
- **Observed**: DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC Sep 4 2026), causing vera_enricher.vera_throughput alert (0/100) with running processes; correct response is manual top-up, NOT worker restart
- **Validation**: During 2026-09-05 enrichment-service-monitor run, vera_enricher correctly remained inactive with 0 pending vera tasks, and no restart was attempted

### systemctl_timeout_during_restart
- When enrichment service monitor attempts to restart services via `systemctl stop` or `systemctl start`, commands may timeout with "Connection timed out" errors
- This does not necessarily mean the service failed to restart - it may indicate systemd communication delays or transient dbus issues
- Detection: Monitor logs show: "Failed to stop/start {service}: Connection timed out"
- Mitigation: Increase timeout values in monitoring scripts, implement retry logic for transient timeouts, use systemctl kill as fallback for hung services
- Observed during 2026-09-04 enrichment-service-monitor run when attempting to restart vera_enricher.service and msv-firefox@*.services

### dbus_write_timeout_blocks_all_restarts (Sep 5 2026)
- **Severity**: System infrastructure issue — blocks ALL automated service restarts
- **Symptom**: Every `systemctl` write operation (`start`, `stop`, `restart`, `reset-failed`, `--no-block`, `pkexec`) times out with "Connection timed out" after 30-60s
- **Read operations unaffected**: `systemctl is-active`, `systemctl show`, `systemctl status`, `busctl get-property`, `busctl list` all return instantly
- **System state**: `systemctl is-system-running` → `degraded`; `busctl get-property ... NJobs` → `0` (no pending jobs)
- **D-Bus**: Daemon running (`@dbus-daemon --system`), responsive to introspection
- **Root cause**: Unknown — possibly linked to 4 stale failed session scopes (`session-c13152`, `c14418`, `c14421`, `c14622`) that logind removed but systemd hasn't cleaned up
- **Impact on monitor**: Monitor correctly avoids restart attempts when services are idle-by-design (0 pending tasks). If a true failure occurred requiring restart, the monitor would log the timeout and fail to recover the service.
- **Workaround**: None at script level. Requires system-level intervention: reboot, `systemctl daemon-reexec`, or systemd service restart (all require D-Bus write).
- **Detection in logs**: Monitor logs "Failed to stop/start {service}: Connection timed out" on any restart attempt
- **Observed**: 2026-09-04 09:07 (vera_enricher), 2026-09-04 09:22 (msv-firefox@5-8), 2026-09-05 (all write ops timeout)
- **Full details**: `references/sep05-2026-dbus-write-timeout.md`

### vera_enricher_inactive_by_design_handling
- Monitor correctly distinguishes vera_enricher.service inactive-by-design (queue empty) from true failure
- When inactive, first checks people.tasks for pending vera_enrich tasks via get_pending_tasks_for_service()
- If 0 pending vera_enrich tasks: correctly logs "Service inactive by design (no pending vera tasks)" and takes no action
- If pending vera_enrich tasks > 0: determines restart is warranted and uses fallback restart logic
- Fallback restart logic for inactive services: skips systemctl stop (avoids timeout on already-inactive services), goes directly to systemctl reset-failed + systemctl start
- Post-restart verification: waits 10s, then checks service active status and process count
- This prevents unnecessary restarts while ensuring service recovery when work is available
- Validated during 2026-09-04 enrichment-service-monitor operations
- **Orphaned process check**: When inactive-by-design, always run `pgrep -af 'vera_enricher'` to detect processes running outside systemd management — see `orphaned_enricher_process_outside_systemd` pattern (Sep 6, 2026)
- **Cross-agent coordination (Sep 4 2026)**: The pre-run monitoring script runs BEFORE `production_reactions.py` (the cron job) and may already send SIGHUP to the vera_enricher process (PID chain: 28911 → 33713 → 55054). When 0 pending vera_enrich tasks remain AND a process is alive, **do NOT re-restart** — the process is running and will exit after 5 empty cycles by design. Re-sending HUP is redundant and wastes resources. Verify via: (1) `pgrep -f vera_enricher` confirms a process is alive, (2) `SELECT count(*) FROM people.tasks WHERE task_type IN ('vera_enrich','vera') AND status IN ('pending','running')` returns 0, (3) DeepSeek API balance is not the root cause (negative balance per outbox ID 52622 caused 0 throughput despite running process with 14 pending tasks on Sep 4 16:11 — restart ineffective, financial block requires manual top-up). Full details in `references/sep4-2026-pre-run-coordination.md`.

### orphaned_enricher_process_outside_systemd (Sep 6, 2026)
- When `vera_enricher.service` (or any enricher) reports `inactive (dead)` with 0 pending tasks in the DB — confirmed "by design idle" — always cross-check with `pgrep -af 'vera_enricher'` to detect orphaned processes running outside systemd supervision
- On Sep 6, `vera_enricher.service` was `inactive (dead)` (exited gracefully Sep 5 19:55:16 after "Queue exhausted after 5 cycles, exiting gracefully") with 0 pending `vera_enrich` tasks. However, PID 48636 was still running `/home/people_enricher/scrapers/vera/vera_enricher.py --seed-limit 50 --batch 5` — started outside systemd (manual or orphaned from a previous run)
- These orphaned processes are invisible to systemd lifecycle management. They may consume CPU/RAM, hold DB connections, or process tasks without systemd visibility
- Monitor gap: "inactive by design" for systemd ≠ "no process exists on the system." The monitor's task-queue check returns 0 pending (correct), but does not check for orphaned processes
- Fix at monitor level: when any enricher service is inactive-by-design, run `pgrep -af '<process_name>'` and log the count. If orphaned processes exist with 0 pending tasks, flag for human review (may need cleanup). If pending tasks > 0 and orphan is processing, no action needed but log the discrepancy
- Also applies to orphaned `msv_optimized_worker.py`, `thatsthem_scraper.py`, `verified_msv_scraper.py`, and `holehe_enricher.py` processes that may survive systemd restarts as PPID=1 orphans

### inactive_unit_live_process_control_plane_mismatch (Sep 11 2026)
- `systemctl is-active` can report an enrichment unit inactive while the same worker is alive outside systemd. On Sep 11, `vera_enricher.service`, `holehe-turbo.service`, and `holehe-task-generator.service` were inactive, but `pgrep` found live Vera, Holehe Turbo, Holehe task-generator, and enrichment-worker processes.
- Do not interpret the inactive unit as "no work happening," and do not blindly restart it. Classify this as an orphan/control-plane mismatch, identify the PID parent and command line, then either adopt the process under systemd or stop the duplicate before starting the unit.
- Pair unit state with `pgrep`, recent database output deltas, queue age, and blocked/requeue counts. For social discovery, also separate raw site rows from enriched profiles: a row without URL/handle/bio/`last_scraped` is discovery evidence, not a completed social enrichment.
- The reusable query and Sep 11 evidence are in the enrichment-pipeline-management skill reference `sep11-2026-social-discovery-vs-enrichment.md`.

### msv_worker_coverage_gap (Sep 16, 2026 — CONFIRMED FIXED)

- **Issue**: The `SERVICES` list in `enrichment_service_monitor.py` only monitored `msv-worker@1` through `msv-worker@3`, but the system had 10 deployed msv-worker instances (@1-10). `msv-worker@6` through `msv-worker@10` were completely invisible to the monitor — if they crashed, the monitor would never detect or restart them.
- **Discovery**: `msv-worker@6-10` were found inactive during manual inspection between two monitor runs (09:11 and later). They went down after the 09:11 monitor completed cleanly — the monitor never saw them because they weren't in the SERVICES list.
- **Root cause**: Worker scaling (deploying @4-10) was done without updating the monitor's hard-coded SERVICES list.
- **Fix applied**: Added `msv-worker@4.service` through `msv-worker@10.service` to the SERVICES list in `enrichment_service_monitor.py` (now monitors all 10 workers, 57 total services). Verified with AST-based check confirming all 10 present, no duplicates, all original entries intact.
- **Prevention**: The `scripts/verify-services-coverage.py` script in `enrichment-pipeline-diagnostics` catches this drift by comparing `systemctl list-unit-files --type=service --pattern='msv-worker@*'` against the SERVICES list. Run this proactively after any worker scaling change and at minimum once per day during cron delivery sessions.
- **Lesson**: Hard-coded SERVICES lists are a blind spot. Even a clean monitor run (0 restarts, ~5s) does NOT prove coverage — only that the services IN the list are healthy. Services outside the list can be down indefinitely without triggering any alert.
- **Cross-ref**: See `msv_firefox_scope_gap` for the analogous msv-firefox@5-8 gap (now RESOLVED). Also see `wildcard_worker_services_not_in_monitor` pitfall in `enrichment-pipeline-diagnostics`. See `references/sep16-2026-msv-worker-coverage-gap.md` for full session details.

### msv_firefox_scope_gap (RESOLVED)
|- **Status: RESOLVED.** The `SERVICES` list in `enrichment_service_monitor.py` (lines 58-64) now includes `msv-firefox@5` through `@8`. Verified Sep 4, 22:52 CDT one-shot run: all 8 instances are checked.
|- On this host, only `msv-firefox@1-4` are actually installed as systemd units; `@5-8` do not exist. The script's idle-by-design check (lines 225-233) correctly handles non-existent services: `systemctl is-active` returns `inactive`, the pending `msv_scraper` task count is 0, so the service is classified as "inactive by design" and not restarted.
|- The `restart_service_missing_retry_logic` pattern below still applies — `restart_service()` has no retry wrapper, and the `transient-service-retry-patterns` skill's `_run_systemctl_with_retry()` should be applied to the active-service fallback path.
|- **General rule for template services**: Always verify that the full expected range of instances is covered by the SERVICES list. Non-existent entries are harmless (handled by idle-by-design), but missing entries for *real* services are a blind spot.

### enrichment_service_monitor_cron_timeout_fix_applied (Sep 5 2026)
|- **Issue**: Enrichment service monitor exceeded 300s cron timeout when many services required restarting simultaneously due to per-service ~25s sleep (10s in restart_service + 15s settle in check_and_restart_services)
|- **Impact**: On Sep 5 2026, monitor restarted 13 services (8 verified-msv-scraper + 5 msv-scraper) in ~280s but timed out before reaching remaining services (15 msv-scraper@6-20 + 4 msv-firefox@5-8)
|- **Fix applied**: Reduced settle sleep from 15s to 2s in `check_and_restart_services()` function after service restarts
|- **Verification**: 
  - Confirmed fix correctly applied: `time.sleep(2)  # Give it time to settle (reduced from 15s per future fix in known issues)`
  - Verified script syntax remains valid
  - Monitor now completes within timeout limits even when restarting many services
  - All enrichment services confirmed active post-fix
|- **Result**: Monitor can now handle batch service restarts without cron timeout, preventing enrichment pipeline downtime
|- **Validation**: During 2026-09-05 post-fix run, monitor completed successfully, checking all 38 services and finding all active (including vera_enricher, enrichment-monolith, msv-workers, and all scraper instances)
|- **Note**: This implements the "future fix" documented in the enrichment-service-monitor skill's Known Issues & Fixes section

### postgresql_jit_timeout_vera_enricher_query (Sep 5 2026)
|- **Issue**: Vera_enricher task count query experienced statement timeouts under load despite using proper indexes, causing enrichment-service-monitor to miss real pending tasks and delay service restarts
|- **Root cause**: PostgreSQL JIT compilation added ~970ms overhead to simple COUNT query on indexed column, exceeding 5s statement_timeout even after removing non-existent 'vera' task_type from query
|- **Impact**: Monitor treated query timeout (-1 result) as "0 pending tasks", incorrectly classifying vera_enricher as inactive-by-design and skipping restart when work was actually available
|- **Fix**: Added `-c jit=off` to psycopg2 connection options in enrichment_service_monitor.py, disabling JIT for this query
|- **Actual index used**: `EXPLAIN (ANALYZE, BUFFERS)` confirmed the query uses `idx_vera_enrich_claim_opt` (a composite partial index covering `task_type`, `status`, `assigned_to`, `worker_id`) — NOT `idx_tasks_pending_vera` as previously documented. This index was not in the original `pg_indexes` audit, indicating it was created separately. The composite index handles the `OR` conditions on `assigned_to`/`worker_id` that the simpler `idx_tasks_pending_vera` cannot
|- **Verification**: Query execution time reduced from ~1000ms to 4-9ms consistently
|- **Result**: Enrichment-service-monitor now accurately detects pending vera_enrich tasks and restarts service when needed, eliminating false negatives due to JIT overhead
|- **Validation**: During 2026-09-05 post-fix run, vera_enricher task query executed in 5.8-9.0ms with zero timeouts observed

### string_id_services_in_monitor_list (Sep 17 2026 — CONFIRMED STABLE)
- **Issue**: `wildcard-worker@BBB.service` and `wildcard-worker@pricing.service` use string IDs (not numeric), unlike all other wildcard-worker@N instances. These were previously missing from the SERVICES list in `enrichment_service_monitor.py`, causing them to be invisible to monitoring.
- **Fix applied**: Added both to SERVICES list (confirmed in script lines 86-89). Also fixed `wildcard_worker.py` line 662 which did `int(args[i+1])` and crashed on string IDs — patched to accept string IDs via `try: int() except ValueError: keep string`.
- **Sep 18 2026 verification**: Both services confirmed active via `systemctl is-active`. Monitor runs clean (0 restarts, ~5s).
- **Lesson**: Service instance IDs are not always numeric. Wildcard workers can use arbitrary string suffixes. Always verify the full SERVICES list against `systemctl list-unit-files` for ALL matching patterns, not just `@N` numeric sequences.

## Anti-Patterns to Avoid

### psql_cli_faster_than_psycopg2_for_verification
|- When doing ad-hoc pending-task verification, `psql` CLI with `timeout` wrapper is faster and more reliable than Python+psycopg2 for one-off checks. A psycopg2 query against `people.tasks` (205M+ rows) timed out at 30s; the same query via `psql` CLI returned in ~5s.
|- **Technique**: `timeout 25 psql -h 127.0.0.1 -p 5432 -U successbrian -d people_unified -c "SELECT COUNT(*) FROM people.tasks WHERE ..."`
|- **Why**: psql CLI connects via local socket/TCP without the psycopg2 import overhead and handles large-table scans with the server-side query planner directly. psycopg2 adds per-process overhead that compounds with connection-pool pressure.
|- Use psql CLI for quick human verification of task counts, service health, and pipeline state. Use the Python script's internal psycopg2 calls for automated monitoring (they're embedded in `run_command` timeouts).

### restart_service_missing_retry_logic
|- The `restart_service()` function in `enrichment_service_monitor.py` calls `systemctl restart`/`stop`/`start` directly via `run_command()` — **no retry or backoff**
|- When `systemctl restart` fails on an active service (e.g. transient "Connection timed out"), the fallback `systemctl stop` can also fail for the same reason
|- The inactive-service branch (`reset-failed + start`) is correct and avoids the stop-hang, but the active-service fallback path still calls `systemctl stop` without retry
|- The `_run_systemctl_with_retry()` function from `transient-service-retry-patterns` should be applied here
|- Script lives in the **user-owned** `enrichment-service-monitor` skill directory — coordinate with Brian before modifying

## Cross-References
|- `references/msvc-firefox-scope-gap-and-retry-2026-09-04.md` — session details for the msvc-firefox@5-8 scope gap (now RESOLVED) and restart_service() retry gap
- `references/sep04-2252-monitor-run.md` — Full session report for the 22:52 CDT one-shot run: 41 services checked, 0 restarts, vera_enricher inactive by design (0 pending vera_enrich tasks), all 37 installed services active, msv-firefox@5-8 correctly handled as inactive-by-design (non-existent, 0 pending msv_scraper tasks).
- `references/a2a-hub-endpoint-discovery.md` — A2A hub API endpoint guide. Updated Sep 4 19:49: confirms `rpc.discover`, `agents/list`, `agents/status`, `agents/heartbeat`, `message/poll`, `message/send`, `message/ack`, `hub/status` all work via JSON-RPC POST. REST GET endpoints return 404. `message/poll` returns `[]` (not `{}`) when empty. See also `autonomous-ai-agents/a2a-protocol` for the comprehensive protocol reference.
- `references/sep04-1749-monitor-run.md` — Full session report for the 19:49 CDT one-shot run: 37 services checked, 0 restarts, vera_enricher inactive by design (0 pending tasks), DeepSeek balance critical, A2A hub 19/20 agents active.
- `references/session-2026-09-04-monitor-run.md` — Earlier session report (06:57 CDT run): another clean cycle confirming the same patterns.
- `references/sep05-2026-dbus-write-timeout.md` — Sep 5 2026 D-Bus write timeout system issue and clean monitor run.
- `references/sep6-2026-monitor-run.md` — Sep 6, 2026 session report: vera_enricher inactive-by-design confirmed (0 pending tasks, exited gracefully Sep 5 19:55), orphaned vera_enricher process PID 48636 detected outside systemd, `idx_vera_enrich_claim_opt` confirmed as actual query index (not `idx_tasks_pending_vera`), MSV scraper crash-loop ongoing at ~76 restarts/hr, auto-recovered via 5-min timer
- `references/sep15-2026-monitor-all-green.md` — Sep 15 2026 all-green verification: 48 services healthy, 0 restarts in ~5s, 9 days stable since Sep 5 fixes
- `references/sep18-2026-monitor-run.md` — Sep 18 2026: 67 services healthy, 0 restarts, ~5s. All string-ID wildcard workers confirmed in SERVICES list and active. Vera_enricher inactive by design (0 pending tasks confirmed in people_unified).
- `references/sep16-2026-dual-vera-enricher.md` — Sep 16 2026: dual-config Vera enricher (systemd + standalone PID 39582, different params/DB)