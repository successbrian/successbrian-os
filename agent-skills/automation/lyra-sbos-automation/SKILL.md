---
name: lyra-sbos-automation
description: Building Lyra SBOS automation services for Lyra on Alpha.
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Lyra SBOS Automation

Building and deploying Python modules + systemd services for Lyra's autonomous SBOS operations.

## Pitfalls

- **psycopg2 SimpleConnectionPool**: use `getconn()/putconn()`, NOT `pool.connection()` (AttributeError)
- **Timer-triggered services**: must be `Type=oneshot` + `--once`, not `Type=simple`
- **Always-alive services**: need `Restart=always` + `RestartSec=10`
- **Lyra's 15-min daemon runs in the hermes-agent venv (Py 3.11) with NO psycopg2 and NO pip.** Any module the daemon imports must NOT depend on psycopg2/psycopg/asyncpg. Shell out to `psql` via subprocess instead — the daemon already does this in `health_check.py`. Local unix-socket peer auth is passwordless and hits the same DB: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central`. (If you `import psycopg2` the daemon silently catches the ImportError and the check reports `{"error": ...}` — always run new modules with `/home/successbrian/.hermes/hermes-agent/venv/bin/python` to catch this BEFORE deploying.)
- **Daemon restart is required after any edit.** `lyra_15min_health.py` is a `while True: sleep(900)` loop that imports its modules ONCE at startup — editing `health_check.py` or `task_queue_health.py` does nothing until `sudo systemctl restart lyra-15min-health.service` (sudo is passwordless for the successbrian user).
- **`psql -t -A` still prints command tags.** A statement like `UPDATE ... RETURNING id` outputs the ids followed by a trailing `UPDATE <n>` tag line. Filter non-int lines (`try: int(x) except ValueError: continue`) instead of assuming every line is a value.
- **health_check.py service-name false alarms**: the real unit is `sbos-monitor` (NOT `sbos-autonomous-monitor`), and `n8n` has NO local systemd unit — check n8n only via `curl localhost:5678/healthz`, never `systemctl is-active n8n`. A wrong name here fires a failed restart every 15 min forever.
- **Two goals tables, one loose `goal_id`.** `successbrian_os.tasks.goal_id` has no FK and references EITHER `public.goals` OR `successbrian_os.sbos_goals` (most match `public.goals`). Any query resolving goal status must LEFT JOIN both, and handle `NULL` in `COALESCE` — `g1.status IS NOT NULL AND ...` evaluates to FALSE (not NULL) when g1 has no row, so it short-circuits the fall-through to g2.
- **`NOT stuck` NULL trap in SQL FILTER clauses.** `stale_flag = 'stuck'` yields NULL when `stale_flag IS NULL`, so `WHERE goal_active AND NOT stuck` silently drops non-stuck rows. Coerce with `(stale_flag = 'stuck') IS TRUE`.
- **DB endpoints**: `/var/run/postgresql` (peer auth, passwordless), `100.118.53.47:6432` (pgbouncer, needs PGPASSWORD), and `100.118.53.47:5432` (direct — REFUSED) all reach the same `ecosystem_central`. Prefer the local socket.
- **`from sbos_db import ...` → MOCKED TO A NO-OP, not an error.** Under the daemon's psycopg2-less venv, the shared DB helper `sbos_db` fails to import and gets replaced by a mock whose functions return success/no-op. Calls *appear* to run but write NOTHING — this is the root cause of "alerts silently vanishing" (`production_alerts` empty while criticals fired; everything logs clean, zero rows land). Grep any new module for `import psycopg2` / `from sbos_db` before deploy, and shell out to `psql` via subprocess instead.
- **Alert escalation → `public.briefing_items` (flags-for-Brian).** Ecosystem flags meant for Brian are routed to the Altair briefing queue via `alert_escalate.py`, NOT email/A2A/`production_alerts`. Dedup key = source+title+level; level→priority map is critical→high, warn→high, info→low; invalid level returns `{error:...}`. See `references/alert-escalation-briefing-queue.md`.

## Deployment

`sudo bash /home/successbrian/deploy_lyra_sbos.sh`

Modules: `~/.hermes/profiles/lyra/scripts/sbos/`

Checklist: syntax | import | getconn/putconn | PGPASSWORD | SOUL.md | systemd | timer | deploy | verify 100%.

## Reference Files

- `references/task-queue-remediation.md` — the at_risk/backlog/pending stall pattern, goal_id resolution, remediation buckets, and escalation rules (task_queue_health.py)
- `references/alert-escalation-briefing-queue.md` — flags-for-Brian routing to `public.briefing_items` via `alert_escalate.py`: dedup key, level→priority map, psql-subprocess requirement, verification pattern
- `references/psycopg2-connection-pool.md` — DB pool pitfall detail
- `references/systemd-service-patterns.md` — service/timer configs
- `templates/sbos-module.py` — starter module template
- `scripts/verify-sbos-modules.py` — deploy verification script
