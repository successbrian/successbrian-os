# Agent Daily Status Check-In Pattern

Implemented Jul 5, 2026. All agents report status at 00:30 daily to a shared table.

## Architecture

```
00:30  status_master.py runs → calls per-agent scripts
       ↓
       Each agent queries its domain (pipeline, deals, revenue, scouts)
       ↓
       Writes to altair.agent_daily_status (PostgreSQL)
       ↓
01:00  ecosystem_health.py reads all statuses
04:00  Meghan reads all statuses for money evaluation baseline
```

## Database Table

`llm_trainer.altair.agent_daily_status`:
- `agent_name` — unique agent identifier
- `report_date` — defaults to CURRENT_DATE
- `status` — healthy, degraded, down, idle
- `tasks_completed`, `tasks_failed` — last 24h
- `summary` — one-line description
- `issues` — what's wrong (if anything)
- `needs_brian` — boolean flag
- `reported_at` — timestamp

## Agent Status Scripts

| Script | Agent | What it checks |
|--------|-------|---------------|
| `status_altair.py` | Altair | Training processes, pipeline throughput, failure rate |
| `status_meghan.py` | Meghan | Revenue stream rankings, money opportunities count |
| `status_dealsdesk.py` | Deal Desk | Grading coverage, Insane/Steal count, top flip title |
| `status_enrichment.py` | Enrichment | Throughput by task type, failure rate, backlog size |
| `status_scouts.py` | Scout Fleet | Active/idle scouts, new people added in 24h |

## Status Determination Rules

- **healthy**: Tasks flowing, no major failures, within normal range
- **degraded**: Some issues (high failure rate, idle scouts, no money opps)
- **down**: Critical failure (0 tasks completed, all scouts idle, no enrichment)
- **idle**: Agent exists but has no work (acceptable for some agents)

## Adding a New Agent

1. Create `status_<agent>.py` following the existing pattern
2. Add it to the AGENTS list in `status_master.py`
3. The agent will automatically be included in the 00:30 check-in

## Consumption

- **1am health check**: Reads statuses, flags down/degraded agents, surfaces to Brian
- **4am Meghan eval**: Reads statuses before evaluating money — knows what's healthy before recommending moves
- **6:30am bus report**: Altair includes agent status in morning brief

## Scripts Location

All scripts live in `/home/successbrian/.hermes/profiles/altair/scripts/`:
- `agent_status.py` — shared writer/reader (imported by all status scripts)
- `status_master.py` — runs all agent status scripts, prints unified report
- `status_altair.py`, `status_meghan.py`, etc. — per-agent collectors
