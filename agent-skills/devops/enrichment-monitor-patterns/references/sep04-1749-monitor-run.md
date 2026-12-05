# Enrichment Service Monitor Run — Sep 4 19:49 CDT

**Invocation**: `python3 enrichment_service_monitor.py --once`  
**Started**: 2026-09-04 19:49:48,194  
**Completed**: 2026-09-04 19:49:59,848 (11.7s cycle)  
**Result**: ✅ Clean cycle — 0 restarts, 0 errors

## Services Checked (37 total)

| Service | Status | Action Taken |
|---|---|---|
| `vera_enricher.service` | inactive (dead) | **None** — 0 pending `vera_enrich`/`vera` tasks in `people.tasks` (schema `people`, DB `people_unified`). Inactive by design. |
| `enrichment-monolith.service` | active | None — healthy |
| `msv-worker@1-3.service` | all active | None — healthy (3/3) |
| `verified-msv-scraper@1-8` | all active | None — healthy (8/8) |
| `msv-scraper@1-20` | all active | None — healthy (20/20) |
| `msv-firefox@1-4` | all active | None — healthy (4/4) |

## vera_enricher Deep-Dive

**Service status**: `inactive (dead)` since Sep 03 17:56:51 CDT (exit code 0/SUCCESS)
**Last journal cycle**: Cycle 1756, batch #5 — "no_pending_vera_tasks (cycle #5 empty)", "Queue exhausted after 5 cycles, exiting gracefully"
**ExecStart**: `python -u /home/people_enricher/scrapers/vera/vera_enricher.py --seed-limit 50 --batch 5 --max-queries 10 --sleep 60`
**Restart policy**: `Restart=no` — does NOT auto-restart (by design)
**DB connection**: `people_unified` DB, schema `people`, table `tasks`, user `successbrian`, via psycopg2 to 127.0.0.1:5432
**Task query**: `SELECT count(*) FROM people.tasks WHERE task_type IN ('vera_enrich','vera') AND status='pending' AND (assigned_to IS NULL OR assigned_to='') AND (worker_id IS NULL OR worker_id='')`
**Result**: 0 pending vera_enrich/vera tasks → `should_restart_service()` returns `False, "Service inactive by design (no pending vera tasks)"` → no restart attempted ✅

**Root cause of inactivity**: Not a failure. The service ran 5 cycles on Sep 3 and found zero pending vera_enrich tasks. It exited gracefully as designed. The `drain_dead_ended()` function in vera_enricher.py (line 136-147) auto-completes stale vera_enrich tasks for persons already marked terminal.

## Historical Context: 09:07 Failed Restart

The monitor log (lines 50-54) shows a prior run at 09:07:31 that found 5 pending vera_enrich tasks
and attempted a restart, but failed with "Connection timed out" on `systemctl stop`. The `restart_service()`
function at that time appears to have tried `stop` before recognizing the inactive state — likely a race
condition where the service was in `activating`/`failed` state (not cleanly `inactive`).

By the next check (09:22), the 5 tasks were gone — they were either drained by `drain_dead_ended()` or
processed. The current `restart_service()` code (lines 245-249) handles inactive services correctly with
`reset-failed + start` (skips `stop` entirely).

**Note**: The `restart_service_missing_retry_logic` pattern (enrichment-monitor-patterns SKILL.md)
remains unfixed — active-service fallback path (`stop + reset-failed + start`) still has no retry on
`systemctl stop`. The `timeout 25 systemctl restart` wrapper provides some protection, but the fallback
`stop` can still fail.

## DeepSeek Balance (Critical)

DeepSeek API key was not accessible from the altair profile's secrets. Per ref tags:
- [ref:vera-deepseek-topup-001] (4h old, critical): DeepSeek balance negative at $-0.35
- [ref:31b22f] (32h old, critical): No automated monitor for balance tracking
- Manual top-up required at platform.deepseek.com

Current impact: vera_enricher has 0 pending tasks, so the negative balance does not affect current operations.
When tasks arrive and vera_enricher starts, it uses SearXNG (not DeepSeek) for search — the DeepSeek
dependency is for other agents. DeepSeek top-up is a separate task.

## A2A Hub Verification

- **Hub**: Node Zero (100.118.196.66:18087), v3.0.0
- **Methods verified working**: `rpc.discover`, `agents/list`, `agents/status`, `message/poll`,
  `message/send`, `hub/status`
- **Altair inbox**: 0 pending messages (`message/poll` with `{agent_id:"altair"}` returns `[]`)
- **Agent roster**: 19/20 active (real-estate-lead stale)
- **Hub messages**: 4 pending total (not for altair)
- **Status posted to meghan-alpha** via `message/send` ✅

## SBOS Action Item

- Inserted into `leads_db.public.action_items` (id=6, worker_type='altair', priority=3)
  — NOT `ecosystem_central` or `sb_os` as previously assumed. Verified Sep 4 19:56.
  See `references/sbos-action-items-table-location.md`.

## Cross-References

- `enrichment-monitor-patterns` SKILL.md — `vera_inactive_by_design`, `healthy_no_restarts`, `systemctl_timeout_during_restart` patterns
- `enrichment-service-monitor-cron-usage` SKILL.md — cron usage, pre-flight sequence
- `transient-service-retry-patterns` SKILL.md — `_run_systemctl_with_retry()` gap in `restart_service()`
- `references/a2a-hub-endpoint-discovery.md` — updated A2A method inventory
- `references/session-2026-09-04-monitor-run.md` — prior session report (06:57 CDT run)
