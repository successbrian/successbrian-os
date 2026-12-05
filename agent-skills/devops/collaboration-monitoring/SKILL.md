---
name: heartbeat-alert-pattern
description: Reference for the heartbeat alert pattern used by cron scripts on SuccessBrianOS
type: reference
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Heartbeat Alert Pattern

## Pattern Overview

Cron jobs on SuccessBrianOS write status to `~/.a2a-alert`, which is then read and reported by the agent before being cleared.

## Implementation

**Step 1: Script writes alert**
```python
# In heartbeat/cron scripts
alert_path = Path.home() / ".a2a-alert"
alert_path.write_text(f"""# Heartbeat: {timestamp}

## Training
Training {status}: step {step}/{max_step}, epoch {percent}%, loss {loss}

## System
- Tctl: {tctl_temp}°C
- Load average: {load_avg}
- Memory: {mem_available}MB available

## Action Items
- Continue monitoring
- Report any issues
""")
```

**Step 2: Agent reads and reports**
```bash
# Agent reads the alert file
read_file ~/.a2a-alert
# Extracts and formats key metrics for delivery
```

**Step 3: Clear after reporting**
```python
# After reporting, clear the alert file
write_file ~/.a2a-alert, content=""
```

## Observed: June 27, 2026

- Training status comes from PostgreSQL `llm_trainer.altair.training_runs` table with JSON `metrics` field
- Query pattern: `SELECT (metrics->>'step')::int, (metrics->>'loss')::float, (metrics->>'epoch')::float, metrics->>'status' FROM altair.training_runs ORDER BY created_at DESC LIMIT 1`
- Connect via socket: `psql -h /var/run/postgresql -U successbrian -d llm_trainer`
- Sensors output: `Tctl: +93.4°C` and `edge: +81.0°C` (grep with `-E "(Tctl|edge)"`)
- `uptime` shows load averages (1/5/15 min format)
- Alert file format uses numbered lines with `|` delimiter