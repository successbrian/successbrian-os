---
name: service-monitor-verification
description: Verify service monitor lists cover all actual systemd units
version: 1.0.0
tags: [monitoring, service-management, verification, drift-detection, systemd]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Service Monitor Verification

## Purpose
Detect and prevent configuration drift in service monitor scripts where the tracked SERVICES list becomes out of sync with actual systemd units.

## When to Use
- Setting up a new service monitor script
- Fixing a service monitor that missed detecting a down service
- Auditing existing monitors for completeness
- After adding/removing service instances (e.g., scaling workers from @1-8 to @1-10)
- As a post-fix verification step (always run after modifying any service monitor)

## The Core Problem
Service monitor scripts typically hardcode a list of services to track:
```python
SERVICES = ["svc@1.service", "svc@2.service", ...]
```
When new service instances are created (e.g., `svc@9.service`, `svc@10.service`), they are not in this list. The monitor silently skips them — no error, no restart, no alert. Down services go undetected, and the monitor reports "all healthy" while services sit dead.

**Real-world instance (Sep 19 2026)**: `enrichment_service_monitor.py` only listed `verified-msv-scraper@1` through `@10`, but the system had 12 deployed instances (`@1`–`@12`). `verified-msv-scraper@11` and `@12` were both inactive and completely invisible to the 5-minute auto-recovery timer — the monitor reported clean status while two services sat dead. The script's SERVICES list also lists `msv-worker@1` through `@10` (script lines 28-37), and `msv-firefox@1`–`@8` (lines 68-75), all verified active.

**Resolution (Sep 19 2026)**: Confirmed both @11 and @12 inactive via `systemctl is-active`. However, `systemctl list-unit-files verified-msv-scraper@11.service verified-msv-scraper@12.service` returned 0 unit files — these instances are not loaded as systemd units. The real action item is to verify the intended instance count matches the deployed units before patching the monitor list. All 10 monitored instances (@1-@10) were confirmed active.

**Real-world instance (Sep 19 2026, 13:55 CDT)**: `enrichment_service_monitor.py` lists `wildcard-worker@1` through `@10` (10 instances) in its SERVICES list, but the system has `wildcard-worker@1` through `@12` plus `wildcard-worker@BBB` and `wildcard-worker@pricing` (14 total). Four instances (@11, @12, @BBB, @pricing) are completely invisible to the 5-minute auto-recovery timer. All 4 are currently active, but a crash would go undetected. String-ID instances (`@BBB`, `@pricing`) are especially easy to miss because they don't fit the numeric `@N` pattern when scanning the SERVICES list. Action item logged as SBOS goal#2084/task#15544.

**Lesson — template instance drift**: Template-based services (e.g., `verified-msv-scraper@.service`, `msv-worker@.service`, `wildcard-worker@.service`) can grow beyond the count the monitor was written with. These are NOT auto-discovered — the monitor must be manually updated. Check template-based services FIRST when investigating why a monitor is missing services. Also, the monitor's SERVICES list should be verified against `systemctl list-unit-files '<template@*.service>'` to confirm the list covers all actual units.

**Lesson — string-ID instances**: Template-based services can use non-numeric instance IDs (`@BBB`, `@pricing`, etc.) that are invisible when auditing the SERVICES list by numeric range. Always cross-check against `systemctl list-units --type=service` which shows ALL instantiated units regardless of ID format.

**Lesson — verify deployed count before patching**: If the missing instances have no unit files at all, the "fix" is not to add them to the monitor — the fix is to confirm whether they should exist. A monitor list can only cover services that are actually deployed as units.

**Post-fix verification (Sep 19 09:17 CDT)**: Monitor `--once` run completed in ~6 seconds, 0 restarts. All 10 monitored verified-msv-scraper instances (@1-10) confirmed active. vera_enricher restarted by monitor during the day when pending tasks existed (cycle-by-cycle restart pattern confirmed expected behavior — batch worker exits gracefully when queue empty). Timer active, firing every 5 minutes.

**Post-fix verification (Sep 18 17:50 CDT)**: Monitor `--once` run completed in ~4s, 0 restarts. 43/44 services active — only `vera_enricher` inactive by design (0 pending `vera_enrich` tasks confirmed via direct psql in 103ms; process exited "Queue exhausted" after 5 cycles). Timer active, firing every 5 minutes. Note: enrichment-service-monitor SKILL.md still claims "MSV enrichment workers (1-3)" despite script listing 10 (`@1-10`) — verify doc/script alignment when auditing.

**Lesson — crash-loop ≠ code bug**: When the monitor restarts crash-looping services, always check `journalctl -u <service> --since <restart_time>` for Python tracebacks BEFORE investigating config. On Sep 5, 10 MSV scraper services crashed from `_mark_person_verified(person_id)` missing `conn` argument — the monitor restarted them but they crashed again because source code was unfixed. Monitor restarts mask code bugs. See `enrichment-pipeline-diagnostics` pitfall on post-restart code-fix workflow.

## Detection Pattern
Cross-check the monitor's SERVICES list against actual systemd units:
```bash
# Get all instantiated units from a template
systemctl list-unit-files 'template@*.service' 2>/dev/null

# Compare against what the script tracks
grep -oP '(?<=\")[^\"]+\.service' monitor_script.py | sort -u
```

## Post-Patch Verification

After adding/removing services to a monitor script, run more than just `scripts/verify-service-list.py`. Verify syntax validity, no duplicates, service ordering, and execution viability. See `references/post-patch-verification.md` for the full verification commands covering all five checks (used Sep 19 2026 after patching `enrichment_service_monitor.py` to add verified-msv-scraper@11-12).

## Verification Checklist
- [ ] Every systemd unit matching the template pattern is in SERVICES (check `systemctl list-units --type=service --all` — includes string-ID instances like `@BBB`, `@pricing`)
- [ ] Script parses as valid Python (or relevant language)
- [ ] SERVICES list count matches or exceeds actual unit count
- [ ] No phantom entries reference non-existent units
- [ ] Timer/cron is active and running
- [ ] No numeric-only bias — verify string-ID instances are included
- [ ] No duplicate entries in SERVICES list
- [ ] Post-patch execution test passes (`script.py --once` exits 0)

## Pitfall: Hardcoded SERVICE Lists Drift
**Never trust a hardcoded SERVICES list without verification.** Adding a single service instance (e.g., wildcard-worker@9) without updating the monitor means that service becomes invisible to auto-recovery. The most dangerous config drift is the *silent* kind — where the monitor says everything is fine while missing dead services.

**Rule**: After any change to the monitored service set (add, remove, rename), re-verify the SERVICES list and re-run the monitor once with `--once` to confirm it sees all units.

## Pitfall: Script File Version Drift
**When two script files exist for the same monitor (e.g., `service_monitor.py` vs `service-monitor.py`), verify which is canonical before running.** The older version may have wrong LOG_FILE paths, incomplete service lists, missing CLI flags (like `--once`), and no DB timeout handling. The file with a more recent modification date and the one referenced in SOUL.md or task instructions is usually canonical.

**Real-world instance (Sep 18 2026)**: `enrichment_service_monitor.py` (underscore, 15.6KB, Sep 17) was canonical with correct LOG_FILE path, 68 services, and `--once` support. `enrichment-service-monitor.py` (hyphen, 10.8KB, Sep 3) was outdated with wrong `/tmp/` log path, 37 services, and no `--once` flag. Both files existed in the same directory — running the wrong one silently produces incorrect results.

**Rule**: When a skill directory contains multiple script files for the same purpose, compare modification dates, check LOG_FILE paths, count SERVICES list entries, and verify CLI flags match the documented usage before executing. Cross-reference with any path mentioned in task instructions or SOUL.md. See `references/script-version-drift.md` for details.

## Template-Based Services Special Case
Services instantiated from a template (e.g., `wildcard-worker@.service`, `msv-scraper@.service`) can grow beyond the count the monitor was written with. These are NOT auto-discovered — the monitor must be manually updated. Check template-based services FIRST when investigating why a monitor is missing services.

## Pitfall: pgrep Ghost Matches
`pgrep -f <pattern>` can return transient PIDs that match briefly between calls but don't survive to the next `ps` check. On Sep 19 2026, `pgrep -f thatsthem_slow_scraper` returned two PIDs (34532 and 37830), but 37830 didn't appear in `ps aux` or `ps -p` — a race/ghost match. **Always verify pgrep results** with `ps -p <pid>` and `ps aux | grep <pattern>` before acting on them. A 2-step check (pgrep → ps-verify) takes seconds and prevents phantom-process false positives.

## Pitfall: Cron-Env DB Auth
Database queries from cron environments may fail with auth errors even though the user's interactive session works fine. Cron doesn't inherit PG* environment variables (PGHOST, PGUSER, PGPASSWORD, PGDATABASE). Use `su - <user> -c "psql ..."` for reliable cron-based DB checks, or ensure PG* vars are explicitly set in the cron environment. See the `pgpassword-cron-fix` skill for the fix.

## Cross-Node Check Limitation
From cron SSH shells, remote nodes (e.g., Zero) may be unreachable while local nodes (Alpha) work fine. For cross-node process checks, either run the check on the target node directly or check process state via the database rather than SSH. Alpha and Zero have different public IPs — they run simultaneously at the same rate, no staggering needed. See `references/thatsthem-slow-scraper-watchdog-sep19.md` for a worked example.

## Auto-Verification Script
See `scripts/verify-service-list.py` for automated drift detection. Validates:
- Script syntax validity (AST parse)
- All wildcard-template instances are in the SERVICES list
- No unexpected phantom entries beyond known range
- Core services present

Run after any change to the monitored service set.

For comprehensive post-patch verification (syntax, duplicates, ordering, execution test), see `references/post-patch-verification.md`.

**Case study**: See `references/sep17-wildcard-worker-resolution.md` for the Sep 17 2026 resolution of a 4-service wildcard-worker coverage gap (string-ID instances + numeric overflow) and the Sep 18 verification confirming all 52/53 services healthy.

## Related Skills
- `enrichment-service-monitor` — specific monitor that had wildcard-worker@9-10 drift; user-owned, needs `hermes curator adopt` for direct patching
- `service-monitoring-timeout-handling` — timeout aspects of service monitoring
- `enrichment-pipeline-diagnostics` — pipeline health monitoring
