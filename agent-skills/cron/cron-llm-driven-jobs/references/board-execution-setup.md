# Board Execution Setup

## Current State (2026-10-22)

The board of directors system is fully built but NOT wired to execute.

### What exists:
- **Charter**: `board/CHARTER.md` — priority stack: Brian's life > income > unblocking > family > ecosystem
- **Harness**: `board/harness/session.py` — full orchestrator (agenda → seats → gate → sink → minutes)
- **Config**: `board/config/brian.yaml` — 9 seats, Morpheus model, deadline 3600s
- **Agenda system**: `board/harness/agenda.py` — loads from ledger
- **Seats**: `board/harness/seats.py` — 9 board members
- **Decision sink**: `board/harness/sinks.py` — JSONL + SecondBrain sinks
- **Quiet-window rules**: crontab pauses AI cadence Mon-Fri 02:00-05:00
- **Spencer routine**: `tools/spencer/routines.yaml` references `board-of-directors-daily` (empty cron_id)

### What's MISSING:
- No crontab entry to execute `python3 board/harness/session.py board/config/brian.yaml`
- No Hermes cron job for the board
- No systemd timer/service

## Execution Command

```bash
cd /home/successbrian/successbrian-os
python3 board/harness/session.py board/config/brian.yaml
```

## Recommended Schedule

```
30 2 * * 1-5 cd /home/successbrian/successbrian-os && python3 board/harness/session.py board/config/brian.yaml >> /home/successbrian/logs/board-session.log 2>&1
```

- Runs 02:30 AM Mon-Fri (after quiet-window starts at 02:00)
- 2-hour deadline enforced by agenda.deadline_s=3600
- Runs as successbrian (Unix socket DB auth, same as other crons)

## Verification

```bash
# Check if board ran today
ls -la ~/workspace/altair-brain/inbox/board-minutes-20261022.md

# Check decisions
cat ~/board-decisions.jsonl | tail -5

# Check health notes
grep "HEALTH:" ~/logs/board-session.log | tail -5
```

## Reference: Spencer Routine

The `tools/spencer/routines.yaml` file defines `board-of-directors-daily` as:

> Atlas Discovery (tools/atlas/discovery.py) scans the graph and registers and mints board agenda items - readiness assessments, stale/orphan top-level nodes, gates without criteria - each with source=atlas-discovery. Deterministic; runs before the 02:00 AI cutoff so the 02:30 board session sees a fresh queue.

This means the board has TWO execution dependencies:
1. The discovery scan (should run before 02:00 to populate agenda)
2. The board session itself (runs at 02:30)

Both need to be wired.

## Related

- `board/CHARTER.md` — board rules and priority stack
- `board/README.md` — full documentation
- `board/harness/session.py` — session orchestrator code
- `AGENT_CONTRACT.md` Section 14 — board gets the machine