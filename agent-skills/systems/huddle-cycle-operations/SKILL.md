---
name: huddle-cycle-operations
description: "Run huddle daily cycle: pre-flight, background, report."
version: 1.0.0
author: altair
tags: [huddle, cron, operations, background-execution, monitoring]
category: systems
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle Cycle Operations

## When to Use

- Running `daily_cycle.py` autonomously (cron or manual)
- Verifying the ecosystem is healthy before triggering huddles
- Monitoring a background daily cycle run to completion
- Validating that the "no huddles needed" fast-path is real, not a silent failure

## Daily Cycle Overview

The daily cycle (`daily_cycle.py`) has 5 phases:

1. Scan — `scan_for_upgrade_potentials()` checks disk space (>85% threshold), unmanaged gateway processes, A2A hub health
2. Agenda — `determine_todays_huddle_targets()` checks VP weekly minimums, pending requests (48h, >=2 per VP triggers a huddle), CEO decisions
3. Huddles — up to 3 local-profile VPs (Gamma-node agents like meghan-alpha are skipped — no local profile)
4. Post-huddle — MEMORY.md, knowledge_bridge, agent_dreams, follow-up detection (all inside `run_huddle.py`)
5. Ecosystem services — identifies multi-agent request clusters

## Pre-flight Checklist (always run before daily cycle)

1. No stuck `status='active'` rows in `huddle_sessions` (indicates prior crash)
2. No concurrent `daily_cycle.py` process already running (prevents cron contention)
3. All 13 huddle DB tables EXIST in `ecosystem_central`
4. At least one local VP profile exists in `~/.hermes/profiles/` (meghan-alpha is Gamma-node, intentionally absent)
5. Disk space < 85% (else scan creates spurious disk-space request)
6. A2A hub responds with >=10 agents on `agents/list`

Run the one-shot check: `python3 references/daily_cycle_preflight_check.py`

For the durable preflight, stale-session cleanup, completion checks, side-effect verification, and isolated behavior-probe pattern, read `references/daily-cycle-verification.md`.

## Background Execution Pattern

Huddles are slow: each huddle = 6 `hermes chat -q` turns x 180s cap = ~13-18 min. Three huddles = ~54 min max. Always run in background:

```bash
cd ~/.hermes/profiles/altair/skills/huddle-management-system/scripts && python3 daily_cycle.py
```

- Use `terminal(background=true)` — returns immediately with a PID
- `notify_on_complete` is UNSUPPORTED in cron/one-shot sessions — poll manually
- Poll via `process(action="wait")` or `process(action="poll")`
- Read the report file at `/tmp/huddle_daily_cycle_<YYYYMMDD>_<HHMM>.txt` to monitor progress

## Interpreting the Report

- Short report (~8 lines, no Phase 3/4/5): Normal fast-path. All minimums met, 0 pending requests, 0 upgrade potentials. `daily_cycle.py` returns immediately after Phase 2, so a valid fast-path report deliberately omits both `Daily Cycle Complete` and `Report saved`. Never treat those two footer lines as required acceptance evidence for the no-huddle path.
- Phase 1 must log `Found 0 upgrade potentials` from an uncaught successful scan, not `Scan failed:`.
- Phase 2 must log `Today's huddle targets: 0` from successful agenda determination, not `Agenda generation failed:`.
- Require the explicit no-huddles line and read the timestamped report back from disk.
- Also verify the cycle process has exited and no `status='active'` huddle session remains.
- Full report (Phase 3 onward): Huddles were run. Watch for `[timeout]` or `[huddle-turn-blocked]` — indicates kilocode/free degradation.
- "Scan failed:" or "Agenda generation failed:": Exception caught in Phase 1 or 2. Not a clean exit.

## Scheduled scan + agenda capture

When a cron job runs the scan and agenda together:

1. Capture the timestamp once before either command: `ts=$(date +%Y%m%d_%H%M)` and `today=$(date +%Y-%m-%d)`.
2. Build the output path from the captured timestamp: `out=/tmp/huddle_scan_${ts}.txt`. Do not rely on command substitution embedded directly in a filename when the execution wrapper may quote or defer it.
3. Truncate the file once, append both command outputs, and record each exit code separately. Exit nonzero if either command fails.
4. Verify the file exists and read it back before reporting success. A zero shell exit alone is not proof that the requested artifact was written.
5. Pass the captured `today` value explicitly to `agenda --date "$today"` so the scan and agenda cannot drift across midnight.
6. Keep reporting semantics strict: `Found 0 upgrade potentials` means the scan found no critical infrastructure issue. High-priority agenda items are follow-up work, not automatically critical incidents. If the cron contract says to report only critical issues and none were found, use `[SILENT]` rather than promoting high-priority agenda items to critical — BUT if the scan is clean yet stale pending requests exist in `huddle_requests` (see `huddle-scan-session-notes` → `references/stale-backlog-resolution.md`), report the backlog instead of `[SILENT]`.

See `references/cron-output-capture.md` for the tested command pattern and verification checklist.

## Validating "No Huddles Needed"

When report says "No huddles needed today — all minimums met, no pending requests", verify:
- Phase 1 must log "Found 0 upgrade potentials" (scan ran without exception, NOT caught by except)
- Phase 2 must log "Today's huddle targets: 0" (determination ran, NOT an error)
- Read back the timestamped report path and require the Phase 1, Phase 2, and no-huddles lines. A zero process exit code alone is not proof that the artifact was written correctly.
- If either shows "Scan failed:" or "Agenda generation failed:", it is an error not a clean exit
- Treat the huddle result and unrelated preflight intel separately: a healthy no-huddle fast-path does not justify suppressing critical unanswered ref tags or other high-signal exceptions surfaced during the run.

### Fast-path acceptance pattern

A valid fast-path report intentionally stops after Phase 2 and therefore omits `Daily Cycle Complete` and `Report saved`. Do not rerun the cycle or manufacture those footer lines. Confirm the exact timestamped report exists, the process has exited, and no `huddle_sessions.status='active'` rows remain. Phases 3–5 did not run, so do not claim MEMORY/knowledge_bridge/dream/follow-up side effects. For a worked example and exact verification checklist, see `references/fast-path-acceptance-2026-09-11.md`.

## VP Cadence Notes

- Cadence counts use UNION ALL of left_agent + right_agent in huddle_sessions (fixed Aug 26) — both sides count
- meghan-alpha's cadence comes from a separate nightly CEO-huddle cron (~23:00), NOT from the daily cycle
- Monday mornings: meghan-alpha may show 0/2 due to week reset before nightly huddle — timing artifact, not a real miss
- trafficstreemz/vera/lyra can correctly show exactly 1/1 mid-week — satisfies minimum, not a near-miss
