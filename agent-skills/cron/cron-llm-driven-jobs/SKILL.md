---
name: cron-llm-driven-jobs
title: Schedule LLM-driven cron jobs
description: Create cron jobs that run as autonomous agents
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# cron-llm-driven-jobs

Creating LLM-driven cron jobs that inject a prompt into a fresh session and run as autonomous agents.

## Creation Pattern

Register jobs via the `hermes` CLI — there is NO `cronjob` tool available to subagents
(even when a task brief says "use the cronjob tool"; the CLI is the real mechanism).

```bash
# LLM-driven job (prompt injected into a fresh agent session)
hermes cron create "0 8 * * *" --name "job" --skill my-skill --deliver local \
  "Self-contained task prompt..."

# Script watchdog / no-agent job (script stdout delivered verbatim)
hermes cron create "30 5 * * 1,2" --name "job" --script my_script.py --no-agent --deliver local
```

See `references/hermes-cron-cli.md` for the full flag reference, no-agent script
requirements (`~/.hermes/scripts/`), and verify/manage commands.

## Two Types

| Type | no_agent | Use |
|------|----------|-----|
| LLM-driven | False | Complex reasoning, building |
| Script watchdog | True | Run script, report status |

## no-agent Script Jobs

## no-agent Script Jobs

- `--no-agent` + `--script <file>` = the script IS the job; stdout delivered verbatim.
- Script filename MUST live in `~/.hermes/scripts/` (NOT `~/scripts/`); scheduler resolves
  it there. Copy + `chmod +x` before creating the job.
- `--deliver local` lands output in the local store (no Telegram push). Empty stdout = silent
  (watchdog pattern: print only on failure).
- `.sh`/`.bash` run via bash; everything else via Python. Script must be self-contained
  (no prompts, no stdin, handles its own errors). For "write summary row + print it", do the
  DB write AND `print()` in the same script.
- **[SILENT] reporting for cron jobs**: When a script runs and produces no actionable delta, the
  final output MUST be exactly `[SILENT]` (nothing else). Never emit "all systems nominal", "no
  action taken", or re-list known alerts. For production tracker cron jobs specifically: after
  running `production_tracker.py`, check for NEW critical alerts only — query:
  ```sql
  SELECT count(*) FROM production_alerts
  WHERE severity='critical' AND acknowledged=false AND resolved=false
  AND triggered_at > NOW() - INTERVAL '1 hour';
  ```
  If 0 after a fresh run, emit `[SILENT]`. The tracker itself deduplicates by checking for
  existing unacknowledged rows on (pipeline_name, metric_name) before inserting.

## LLM-Driven Rules

1. Self-contained: Fresh session has NO context. Write complete instructions.
2. Handle all errors: Can't ask questions. Build error handling in.
3. No recursive cron: Jobs can't create more jobs.
4. One task per run: "Pick first FAIL, fix, stop."
5. Specify skills.
6. Delivery: 'origin', 'local', or 'all'.

## Session Pattern

- */15 min: Health check (script)
- 04:30 daily: Rollup audit
- 08:00 daily: Phase builder (LLM)
- 09:00 daily: Backend builder (LLM)
- Every 4h: Monitor watchers (LLM)

## Heartbeat Integration

After creating cron jobs, update HEARTME.md with current state. Also update memory/YYYY-MM-DD.md with what was accomplished.

## Deployment Completeness Checklist (CRITICAL — Board Lesson 2026-10-22)

Building a system component ≠ wiring it to execute. The board of directors (Oct 2026) had: full charter, harness with 9 seats, agenda, brief builder, decision sink, session orchestrator, and quiet-window crontab rules — but the actual execution cron entry was never created. The system paused for the board but nothing ran it.

**Always verify execution wiring after deployment:**

1. **Cron entry exists?** — `crontab -l | grep <component>` and `/etc/cron.d/` — not just the code being present on disk
2. **Hermes cron job exists?** — `cronjob action=list` for LLM-driven jobs, or check no-agent script jobs
3. **Systemd service/timer?** — `systemctl list-units --all | grep <component>`
4. **Execution path is correct?** — Does the cron entry call the right script with the right config path? (e.g., `python3 board/harness/session.py board/config/brian.yaml`)
5. **Preconditions satisfied?** — Dependencies (DB, models, lockfiles) are reachable at execution time
6. **Schedule is not conflicting?** — Check no overlapping jobs in the same time window
7. **Silent failure guard?** — The job should produce output even on empty/no-op runs (not silent)

**Board system execution command:**
```bash
python3 /home/successbrian/successbrian-os/board/harness/session.py board/config/brian.yaml
```
**Should run:** `30 2 * * 1-5` (02:30 AM Mon-Fri) via Hermes cron or system cron.
**Reference:** `references/board-execution-setup.md`
