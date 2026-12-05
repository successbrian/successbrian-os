# Agent Status Check-In System

## Overview

Every night at 00:30, all 6 agents report their status to a shared PostgreSQL table. This provides the 01:00 ecosystem health check and 04:00 Meghan money evaluation with a baseline of what's working and what's broken.

## Architecture

```
00:30 — status_master.py (cron: agent-status-checkin)
        ├── status_lyra.py       → 34+ services, restart failures
        ├── status_altair.py     → training, pipeline throughput
        ├── status_meghan.py     → revenue streams, money opps
        ├── status_dealsdesk.py  → grading stats, top flips
        ├── status_enrichment.py → throughput, backlog, failures
        └── status_scouts.py     → 8 scouts batched

01:00 — ecosystem_health.py reads all statuses
04:00 — Meghan's LLM evaluation reads all statuses
```

## Database

**Table:** `llm_trainer.altair.agent_daily_status`

```sql
CREATE TABLE altair.agent_daily_status (
    id SERIAL PRIMARY KEY,
    agent_name TEXT NOT NULL,
    report_date DATE DEFAULT CURRENT_DATE,
    status TEXT NOT NULL CHECK (status IN ('healthy','degraded','down','idle')),
    tasks_completed INT DEFAULT 0,
    tasks_failed INT DEFAULT 0,
    summary TEXT,
    issues TEXT,
    needs_brian BOOLEAN DEFAULT FALSE,
    reported_at TIMESTAMPTZ DEFAULT NOW()
);

-- One row per agent per day (upsert)
CREATE UNIQUE INDEX unique_agent_date ON altair.agent_daily_status(report_date, agent_name);
```

## Usage

**Write status (from any agent):**
```bash
python3 scripts/agent_status.py write <agent_name> <status> \
  --completed N --failed N --summary "..." --issues "..."
```

**Read all statuses (from health check / Meghan):**
```bash
python3 scripts/agent_status.py read
```

## The needs_brian Rule

**Individual agents NEVER set needs_brian=true.** Only Lyra can set this flag, and only after 7 cycles of unresolvable failure. Brian should never see agent health issues — that's Lyra's job.

## Adding a New Agent

1. Create `status_<agent>.py` in the scripts directory
2. Import `write_status` from `agent_status.py`
3. Query your domain, determine status, call `write_status()`
4. Add to `AGENTS` list in `status_master.py`
5. The 00:30 cron picks it up automatically
