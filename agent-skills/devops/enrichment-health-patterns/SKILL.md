---
name: enrichment-health-patterns
description: "Diagnostic patterns for enrichment service health."
version: 1.2.0
tags: [enrichment, msv, diagnostics, troubleshooting]
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Enrichment Health Diagnostic Patterns

## Service Failure vs Queue Exhaustion

When a service like `vera_enricher.service` exits, it may have simply finished all pending work.

Use this sequence **before** declaring a service dead or triggering a restart:

1. **Check task queue status**
   ```sql
   SELECT status, COUNT(*) 
   FROM people.tasks 
   WHERE task_type = 'vera_enrich' 
   GROUP BY status;
   ```
   - If pending = 0 → service completed its work (OK)
   - If pending > 0 → service may be genuinely stuck

2. **Check scraper activity (upstream feed)**
   ```sql
   SELECT COUNT(*) 
   FROM people.people 
   WHERE msv_date > NOW() - INTERVAL '1 hour';
   ```
   - If count > 0 → scrapers are producing data, enrichment is catching up
   - If count = 0 → upstream scrapers may also be down

3. **Check `msv_enriched_at` — DO NOT USE as health metric**
   This field is NULL for 100% of records across the entire database.
   It is not written by any scraper or enricher. Use `msv_date` and `msv_result` instead.

## Vera Enricher Service Specifics

The `vera_enricher.service` has unique behavior compared to other enrichment services:

**Expected Inactivity Patterns:**
- Service exits gracefully after 5 consecutive empty cycles (configurable)
- Designed to stop when no `vera_enrich` tasks are pending
- Normal to see service inactive when task queue is empty
- Will automatically restart when new tasks appear in queue (via path/to/your/actual/trigger)

**Verification Steps When Service Appears Inactive:**
1. Confirm it's truly inactive:
   ```bash
   systemctl is-active vera_enricher.service
   # Returns "inactive" when stopped
   ```

2. Check for truly available work (not just pending, but unassigned):
   ```sql
   SELECT COUNT(*) 
   FROM people.tasks 
   WHERE task_type = 'vera_enrich' 
     AND status = 'pending'
     AND (assigned_to IS NULL OR assigned_to = '')
     AND (worker_id IS NULL OR worker_id = '');
   ```
   - If count = 0 → service inactive is expected (no work available)
   - If count > 0 → investigate why service isn't processing available work

3. Distinguish between "pending" and "available" tasks:
   ```sql
   SELECT 
     status,
     COUNT(*) as total,
     SUM(CASE WHEN assigned_to IS NULL OR assigned_to = '' 
                AND worker_id IS NULL OR worker_id = '' THEN 1 ELSE 0 END) as available
   FROM people.tasks 
   WHERE task_type = 'vera_enrich'
   GROUP BY status;
   ```
   - Shows how many pending tasks are actually available for processing

**Common Misconceptions:**
- Seeing `vera_enricher.service` inactive does NOT indicate failure when queue is empty
- The service is designed to be ephemeral - it starts, processes available tasks, then exits
- Monitoring should focus on task flow, not service uptime for this specific service

## DeepSeek Hard-Stop Interaction (Sep 5, 2026 validated)

When DeepSeek balance is negative (e.g., -$0.35), `vera_enricher.vera_throughput` drops to 0.0 regardless of service state. This is an **external halt**, not a service failure. The decision tree for `vera_enricher` during DeepSeek hard-stop:

| Service State | Pending Tasks | DeepSeek Balance | Action |
|---|---|---|---|
| inactive | 0 | negative | ✅ No action — idle by design (hard stop prevents new work) |
| inactive | >0 | negative | ⚠️ Restart only if genuinely stuck (not just DeepSeek). Restart will be **ineffective** — process will hit HTTP 402. Use `kilo-auto/free` fallback for any tasks that can be processed locally. |
| active | >0 | negative | ❌ Do NOT restart — process is blocked by auth failure, not a crash. Investigating throughput=0 should lead to DeepSeek balance check, not service restart. |
| active | 0 | negative | ✅ No action — no work to process |

**Key principle**: `vera_enricher.vera_throughput = 0.0` during DeepSeek negative balance does **NOT** trigger a monitor restart. The `enrichment-service-monitor` correctly distinguishes "idle by design (0 pending tasks)" from "genuinely stuck (pending tasks > 0 + inactive)". When DeepSeek is the root cause, fixing the balance (manual top-up at `platform.deepseek.com/account`) is the only effective remedy. See `references/deepseek-hard-stop-validation-sep5-2026.md` for the full Sep 5 validation run.

## System-Level vs User-Level Service Detection

⚠️ **Pitfall**: Enrichment services may run at BOTH system-level and user-level
systemd. Checking only `systemctl is-active` (system) can show a service as
inactive while it's actively running via `systemctl --user`.

The `enrichment-service-monitor` script checks system-level services only.
For `vera_enricher`, this is handled correctly (DB check for pending tasks
→ skip restart when 0). But for other services, if the monitor reports
inactive, verify both levels before restarting:

```bash
systemctl is-active vera_enricher.service              # system level
systemctl --user is-active vera_enricher.service       # user level
journalctl --user -u vera_enricher.service --no-pager -n 10
pgrep -f "vera_enricher"
```

**Graceful exit log pattern** (vera_enricher): 5 cycles with
`no_pending_vera_tasks` → `Queue exhausted after 5 cycles, exiting gracefully` →
`Deactivated successfully`. The unit has `Restart=no` by design — this is
normal operation, NOT a failure.

See `references/system-vs-user-service-detection.md` for full details and a
real-world example from Sep 4, 2026.

A2A cross-verification: the `vera` agent (role: enricher) on the A2A hub can
confirm user-level process health even when the system-level service is inactive.

## ⚠️ Pitfall: Do not override idle-by-design (Sep 16 2026, reinforced Sep 19 2026)

When `enrichment_service_monitor.py --once` correctly reports `vera_enricher.service` as
inactive with 0 pending `vera_enrich` tasks, do **NOT** manually `systemctl start` it.
Starting it creates a duplicate process alongside any independently-running instance
(e.g., a `vera_enricher` process launched via `--sleep 300` outside systemd with PPID=1).

**Sep 16 23:10 incident**: Altair manually started vera_enricher after the monitor
correctly left it idle (0 pending tasks). This spawned PID 48688 alongside the
already-running PID 21304 (from 23:02, --sleep 300, outside systemd). Both consumed
resources for zero additional work. Fix: stop the manually-started instance and
`reset-failed` the service to restore its inactive-by-design state.

**Cron-mode enforcement**: In cron mode (no user present), the temptation to "fix" an
inactive service is higher because there's no Brian to say "leave it." The idle-by-design
rule applies STRICTER in cron mode — if you can't ask Brian, do NOT start the service.
Flag it in the cron delivery output instead. The 5-minute timer will handle recovery
when new tasks arrive.

**Sep 19 2026 incident**: Agent ran `--once`, found vera_enricher inactive (gracefully
exited after 5 cycles, 0 pending tasks), and manually reset-failed + started it anyway.
This violated the idle-by-design rule under cron-mode pressure. See
`references/sep19-2026-idle-by-design-override.md` for full analysis and correct
cron-mode response.

**Rule**: Trust the monitor's idle-by-design determination. It queries
`people_unified.people.tasks` with `task_type IN ('vera_enrich')` using
`idx_vera_enrich_claim_opt` index (returns in ~103ms). Only start vera_enricher if
Brian explicitly requests it running.

## PGREP Orphan Check (Sep 16 2026)

After any idle-by-design determination where the service is `inactive (dead)` per
systemd, always cross-check with `pgrep -af '<process_name>'` to detect processes
running outside systemd supervision (PPID=1 means orphaned from a previous launch).
Orphaned processes survive systemd lifecycle, consume CPU/RAM, and may process tasks
invisibly. If found with 0 pending tasks, flag for review.

## ⚠️ Pitfall: Mismatched Dual Vera Enricher Processes (Sep 19, 2026)

When two `vera_enricher` processes run simultaneously with DIFFERENT CLI parameters, that's worse than a simple duplicate — it's a mismatched duplicate that can process tasks inconsistently.

**Sep 19 19:11 CDT**: PID 36107 running `--seed-limit 50 --batch 5 --max-queries 4 --sleep 300` (started 19:01 from user session, PPID=1) alongside PID 64901 running `--seed-limit 50 --batch 5 --max-queries 10 --sleep 60` (started 19:10 from systemd `vera_enricher.service`). The systemd unit defines the canonical parameters — the orphaned instance used different values.

**Why this matters**: `--max-queries 4` vs `--max-queries 10` means the orphaned process queries 40% fewer sources per cycle, potentially missing data the canonical process would catch. `--sleep 300` vs `--sleep 60` means different cycle cadences. Both compete for the same task queue but with different throughput profiles.

**Detection**:
```bash
ps aux | grep vera_enricher | grep -v grep
# Compare CLI args — if they differ, one is orphaned/mismatched
systemctl cat vera_enricher.service | grep ExecStart
# The ExecStart line is canonical; any process with different args is suspect
```

**Resolution**: Kill the non-systemd instance (`kill <PID>`), verify the systemd unit's `ExecStart` parameters are what you want. Do NOT start a second instance with custom parameters — modify the systemd unit instead.

**Rule**: The systemd unit's `ExecStart` is always canonical. Any process with mismatched parameters is orphaned and should be terminated.

## ⚠️ Orphaned In-Progress Tasks (Sep 17, 2026)

**The monitor's task-query checks only `status = 'pending'`.** When a worker exits gracefully ("Queue exhausted") but leaves tasks in `in_progress` status, those are silently orphaned — invisible to the monitor and invisible to pending-count checks. They will only recover when they time out and re-queue (unknown timeline).

On Sep 17 2026: `enrichment_service_monitor.py --once` ran clean (0 restarts, ~5s). Vera_enricher correctly left inactive by design (0 pending tasks confirmed 103ms via `idx_vera_enrich_claim_opt`). But 11 `vera_enrich` tasks were stuck `in_progress` since the worker's last cycle at 17:12 — invisible to every standard check.

**Detection** — when a worker is inactive or unexpectedly quiet:
```sql
SELECT COUNT(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status = 'in_progress';
```
If >0 while worker is inactive → orphaned. The monitor will NOT flag this.

**Why**: Workers can exit between fetching a task and marking it done. Graceful exits after "Queue exhausted" should produce 0 in_progress, but race conditions or kills during write-back can leave them stranded.

**Action**: (1) Report to Brian. (2) Check `completed_at` timestamps to estimate duration stuck. (3) May require manual status reset or worker restart that reclaims them. (4) File bug against worker write-back phase.

Full detail: `references/orphaned-inprogress-tasks-sep17-2026.md`

## Phantom Service Diagnostic (Sep 18, 2026)

When `systemctl is-active <service>` returns "inactive," four distinct states can all produce that result:

1. **Truly dead** — service exists but is stopped. Needs restart if it should be running.
2. **Idle by design** — one-shot worker (e.g., vera_enricher) exited after completing its queue. Healthy. Check pending task count: 0 = OK, >0 = genuinely stuck.
3. **Phantom entry** — no systemd unit file exists at all. `systemctl is-active` returns "inactive" but `systemctl list-unit-files` shows "0 unit files." Stale references, not real services. Confirm: `systemctl list-unit-files <service> | tail -1`.
4. **Orphaned process** — service inactive in systemd but a process is still running outside systemd supervision (`pgrep -af '<name>'` finds a PID, typically PPID=1).

**Diagnostic flow when monitor reports a service inactive:**
```bash
# Step 1: Does the unit file exist?
systemctl list-unit-files <service> 2>&1 | tail -1
# "0 unit files listed" → phantom entry. Clean up references.

# Step 2: Is a process running outside systemd?
pgrep -af '<process_name>'
# If found → orphaned. Check pending tasks before deciding.

# Step 3: Are there pending tasks?
# 0 pending → idle by design, do NOT restart
# >0 pending → genuinely stuck, restart warranted
```

**Sep 18 example**: `wildcard-worker@DD` and `wildcard-worker@EE` returned "inactive" from `systemctl is-active` but had **no unit files** (confirmed via `systemctl list-unit-files`). They were phantom entries — not real services, not failures. Not in `enrichment_service_monitor.py` SERVICES list either.

Cross-ref: `enrichment-monitor-patterns` `msv_worker_coverage_gap` — a service missing from the SERVICES list yields a clean monitor run while staying down indefinitely. Clean run ≠ all healthy.

## ⚠️ Pitfall: Phantom Restart Loop from Service Name Mismatch (Sep 19, 2026)

A monitoring process **outside** the enrichment-service-monitor ecosystem was producing a phantom restart loop that was invisible to both the enrichment monitor AND standard log-based alerting.

**Root cause**: `/home/people_enricher/monitoring/watchdog.py` constructs service names using a template pattern `{worker_name}-worker@{worker_id}` for ALL watched workers (line 58). For MSV workers this produces `msv-worker@1` which exists. For Vera, it produces `vera-worker@1` which **does not exist as a systemd unit** (the actual service is `vera_enricher.service`). Every 60s, the watchdog detects Vera's heartbeat as stale/dead and runs `sudo systemctl restart vera-worker@1` — which silently fails. Result: **119 failed restarts in 2 hours** (Sep 19 ~18:55–19:06 CDT), each appearing in journalctl as a sudo COMMAND entry but triggering no systemd service events, no Telegram alerts, and no restart counter increments (the script's `restart_counts` tracks successes only).

**Why it evades detection**:
1. The enrichment-service-monitor monitors `vera_enricher.service` (correct name) — unaffected.
2. The watchdog's `restart_worker()` returns `False` on failure but doesn't alert — the `check_restart_limits()` function only triggers after 3 *successful* restarts.
3. Journalctl entries show the sudo commands but look like routine operations.

**Detection recipe**:
```bash
# 1. Find phantom restart loops in journal
journalctl --since "2 hours ago" --no-pager | grep "systemctl restart" | awk '{print $NF}' | sort | uniq -c | sort -rn

# 2. Check if a service name maps to a real unit
systemctl list-unit-files "<service-name>" | tail -1
# "0 unit files listed" → phantom, not a real service

# 3. Find watchdog processes that might have wrong naming
ps aux | grep watchdog

# 4. Check what services the watchdog actually monitors
grep -A2 "worker_name in" /home/people_enricher/monitoring/watchdog.py
```

**General lesson**: When multiple independent watchers monitor overlapping infrastructure, a naming mismatch in one watcher produces silent phantom cycles that the OTHER watcher(s) cannot detect. Always verify that a monitoring script's service name construction matches actual systemd unit names: `systemctl list-unit-files` should show the service before the monitor is trusted.

**Post-fix verification (Sep 19 19:07)**: `enrichment_service_monitor.py --once` ran clean — all 50+ services active, 0 restarts, ~5s. No phantom loops from the monitor itself. The watchdog.py naming bug is a separate fix (SBOS task#15585).

## ⚠️ Pitfall: Hidden Throughput Stall — Service Liveness ≠ Task Completion (Sep 19 2026)

All enrichment services can be ACTIVE with live PIDs while the task queue has zero completions. Standard health monitoring (`systemctl is-active`) confirms services are up but reveals nothing about task throughput.

**Sep 19 19:46 CDT finding**: 48/48 services active. MSV task queue: 3,241,714 pending, 0 completed in last hour, ~19k new pending per hour. Workers running but not processing.

**Diagnostic**: Always cross-reference service status with task completion rates when throughput matters:
```sql
SELECT status, COUNT(*) FROM people.tasks WHERE task_type='msv_enrich' GROUP BY status;
SELECT COUNT(*) FROM people.tasks WHERE task_type='msv_enrich' AND status='completed' AND created_at >= NOW() - INTERVAL '1 hour';
```

If completions = 0 while services are active: investigate PgBouncer pool saturation, worker claim query performance, feeder/collector stall, or workers stuck in internal retry loops. See `references/msv-throughput-stall-sep19-2026.md` (in enrichment-pipeline-diagnostics).

**This pattern is NOT caught by enrichment-service-monitor** — that tool checks service liveness, not throughput. Use enrichment-pipeline-diagnostics approach (process status × DB completion data).

## Post-Fix Verification (Sep 16 2026)

**Evening monitor run** (`enrichment_service_monitor.py --once` at 23:10 CDT):
All 68 monitored services healthy — 0 restarts, ~5 seconds. Confirms stability across
all service types (vera, MSV scrapers/firefox/verified, workers, wildcard, monolith,
gemini) through evening hours. Vera_enricher correctly idle-by-design. Monitor timer
(`enrichment-service-monitor.timer`) active and firing every 5 minutes.

See `references/verify-idle-by-design-protocol.md` for the protocol.

## Post-Fix Verification (Sep 17 2026)

**Morning monitor run** (`enrichment_service_monitor.py --once` at 20:55 CDT):
All 68 services healthy — 0 restarts, 5 seconds. Timer active, next trigger 21:00.

**msv-firefox@1 self-recovery observed**: At ~20:56:17 CDT, msv-firefox@1 entered `deactivating` state (likely a crash-loop stop signal from Playwright `Browser.new_context: Target page, context or browser has been closed`). By ~20:56:47 it recovered to `active` with a new PID (3242) without monitor intervention. This confirms improved MSV scraper resilience since the Sep 5 crash incident (76 restarts/hour) — self-recovery within ~30 seconds is now sufficient, and the 5-minute timer cycle catches any that don't self-recover.

**Evening monitor run** (`enrichment_service_monitor.py --once` at 21:20 CDT, Sep 17): All 42 monitored services healthy — 0 restarts, ~5 seconds. Vera_enricher intentionally inactive (exited gracefully Sep 17 17:12 after queue exhausted — 13 enriched in 16 cycles). All 39 MSV-related services confirmed active. Timer active, confirms stability holds into evening hours.

## Post-Fix Verification (Sep 18 2026)

**Monitor run at 01:45 CDT**: `--once` mode — 0 restarts, ~5 seconds, all services healthy. Timer active (confirmed via journalctl: runs at :00 and :05 past the hour, each cycle 4-6s). MSV scrapers have been stable for 12+ days (since Sep 6) — no crash-loop incidents. All 53 monitored services confirmed active. Vera_enricher correctly left inactive by design (0 pending tasks confirmed). No escalation needed.

**Monitor run at 21:10 CDT**: `--once` mode — 0 restarts, ~5 seconds, 34 services active. Timer still running every 5 minutes. Vera_enricher correctly idle — 0 pending `vera_enrich` tasks confirmed via direct DB query in <100ms. No msv-scraper crash-looping observed. All Sep 5-6 fixes stable for 12+ additional days. Second brain writeback confirmed working (correct schema: topic/content/confidence/verification).

**Stability pattern confirmed**: Since Sep 6, all enrichment services have maintained continuous stability through multiple 5-minute monitor cycles with zero manual intervention. The 5-minute timer auto-recovery cycle is sufficient for any transient issues. MSV scraper self-recovery (observed Sep 17) reduces the need for monitor restarts even further.

## Post-Fix Verification — Sep 19 2026

**Monitor run at 01:31:45 CDT** (`enrichment_service_monitor.py --once`):
11 services restarted: vera_enricher + verified-msv-scraper@1 through @10.
All 10 verified-MSV scrapers went inactive in a batch between 01:20–01:31 CDT.
Runtime: 61 seconds (well within 300s cron timeout).
All 63 monitored services confirmed active afterward.
0 pending vera_enrich tasks — vera_enricher correctly idle by design.
Root cause: suspected Cloudflare crash-loop (consistent with Sep 5 incident pattern — 76 restarts/hr).
Second brain writeback confirmed (INSERT 0 1 into public.second_brain, topic: 'Enrichment Monitor 2026-09-19').

**⚠️ Recurrence warning**: Batch inactivation of all 10 verified-MSV scrapers is a recurring pattern (first observed Sep 5, recurred Sep 19). The 5-minute timer catches recovery each cycle, but the underlying Cloudflare crash-loop is not resolved. Monitor for further recurrence. If pattern accelerates (crash-loop rate increases), escalate for scraper-level fix (browser recreation retry or SLEEP_IDLE increase).

## Post-Fix Verification — Sep 20 2026

**Monitor run at 01:41 CDT** (`enrichment_service_monitor.py --once`): All 36 services active, 0 inactive, completed in 6s. vera_enricher was in a mini crash-loop at 01:30/01:35/01:40 (3 restarts in 10 min), stabilized after last restart at 01:40:00 (no further crashes in 01:41 cycle). No pending issues.

**⚠️ Pattern note**: vera_enricher can exhibit short-duration crash-loops (3+ restarts within 10 minutes) that self-resolve within 1 minute of the last restart. This differs from the MSV scraper Cloudflare crash-loop (which requires multi-cycle recovery). If monitoring reports multiple consecutive vera_enricher restarts within an hour but the service stabilizes, wait one full 5-min cycle before escalating — the pattern may self-resolve. If crash-loop persists beyond 30 minutes, investigate resource exhaustion (memory/CPU) or external dependency timeout. Diagnostic detail: `references/vera-crash-loop-cycle-2026-09-20.md`.

## MSV Throughput Diagnosis

The 9k vs 30k gap is NOT a service failure. It is a misunderstanding of metrics.

Correct metrics:
- MSV emails collected: ~34,500/day (from people.emails with source ILIKE '%msv%')
- MSV people scraped: ~12,000/day (from people.people with msv_date set)
- User wants 30k unique PEOPLE per day, not 30k emails.
- Sustained rate: ~9,500-12,000 people/day (32-40% of target).
- Scrapers are working at maximum capacity given current Cloudflare limitations.

## Support Files

- `references/sep19-1911-cron-run.md` — Sep 19 19:11 CDT monitor cycle during idle-by-design: timeline, dual-process audit, cycle timing analysis
- `references/vera-systemctl-fallback.md` — Fallback recovery procedure when systemctl restart fails with timeout/connection errors (see session 2026-09-04 for full context)
- `references/verify-idle-by-design-protocol.md` — Protocol for handling idle-by-design determinations: trust monitor, PGREP orphan check, escalation steps
- `references/system-vs-user-service-detection.md` — System-level vs user-level systemd service detection pattern; when `systemctl is-active` shows inactive but `systemctl --user` shows active
- `references/deepseek-hard-stop-validation-sep5-2026.md` — DeepSeek negative balance ($-0.35) hard-stop handling; decision tree for vera_enricher restart vs. idle-by-design classification
- `references/enrichment-monitor-run-validation-sep5-2026.md` — Concrete validation of the 18:35 UTC one-shot monitor run (11.2s, 0 restarts, 0 timeouts, all 36 services healthy)
- `references/orphaned-inprogress-tasks-sep17-2026.md` — Sep 17 finding: 11 vera_enrich tasks stuck in_progress with worker inactive; monitor checks status='pending' only, misses in_progress orphans
- `references/phantom-service-diagnostic.md` — Sep 18 diagnostic: phantom services (no unit files), idle-by-design, orphaned processes, and the 4-state diagnostic flow
- `references/sep17-2026-evening-monitor-all-green.md` — Sep 17 21:20 CDT evening one-shot run: all 42 services healthy, 0 restarts, ~5s; vera_enricher idle-by-design confirmed again
- `references/sep18-2110-cron-run.md` — Sep 18 21:10 CDT monitor run: 34/34 services active, 0 restarts, ~5s; continuous stability since Sep 6
- `references/sep19-2026-idle-by-design-override.md` — Sep 19 2026: cron-mode idle-by-design override incident and correct cron-mode response
- `references/vera-crash-loop-cycle-2026-09-20.md` — Sep 20 01:30-01:41: vera_enricher mini crash-loop (3 restarts in 10 min, self-resolved), timeline and decision framework

Correct metrics:
- MSV emails collected: ~34,500/day (from people.emails with source ILIKE '%msv%')
- MSV people scraped: ~12,000/day (from people.people with msv_date set)
- User wants 30k unique PEOPLE per day, not 30k emails.
- Sustained rate: ~9,500-12,000 people/day (32-40% of target).

Scrapers are working at maximum capacity given current Cloudflare limitations.