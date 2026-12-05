# Week-Long Coordination — Session Reference

## Overview

The Saturday Pow Wow was replaced with a week-long distributed coordination system. This reference captures the session-specific details for the Aug 2, 2026 session where this change was made.

## What Changed

- **Before:** Synchronous Saturday 8am-12pm CT meeting via `saturday_gate.py` cron gate
- **After:** Distributed writes to `public.weekly_coordination` table throughout the week

## Why the Change

The Saturday Pow Wow had several problems:
1. The `saturday_gate.py` gate silently exits outside the Saturday 8am-12pm CT window — missed summits cannot use the gate as an alternate
2. All agents must be present at once — scheduling conflicts are common
3. The gate produces complete provider chain failure in subprocess context
4. Missed summits = lost work

## The weekly_coordination Table

Created in `ecosystem_central` database, `public` schema.

### Schema

```sql
CREATE TABLE public.weekly_coordination (
    id SERIAL PRIMARY KEY,
    week_start DATE NOT NULL,
    week_end DATE NOT NULL,
    agent_name VARCHAR(100) NOT NULL,
    task_id VARCHAR(100) NOT NULL,
    task_title VARCHAR(255) NOT NULL,
    task_description TEXT,
    category VARCHAR(100),
    priority VARCHAR(20) DEFAULT 'medium',
    status VARCHAR(20) DEFAULT 'pending',
    status_history JSONB DEFAULT '[]',
    assignee VARCHAR(100),
    deadline TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    verification_notes TEXT,
    dependencies TEXT[],
    blockers TEXT[],
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(week_start, agent_name, task_id)
);
```

### Views

- `v_current_week_tasks` — Active tasks for the current week
- `v_weekly_summary` — Summary of tasks by agent and status

### Indexes

- `idx_weekly_coord_week` — on (week_start, agent_name)
- `idx_weekly_coord_status` — on (status)
- `idx_weekly_coord_priority` — on (priority)

## Weekly Schedule

| Day | Time | Action |
|-----|------|--------|
| Monday | 9am | Altair writes weekly goals |
| Tuesday | All day | Agents write progress, blockers, updates |
| Wednesday | 9am | Mid-week check-in |
| Thursday | All day | Active work — completed tasks |
| Friday | 5pm | Week-end review |
| Saturday | 10am | Altair reviews, produces summary |
| Sunday | — | Rest |

## Agent Workflow

1. **Write** — Each agent writes to `weekly_coordination` when they have updates
2. **Read** — Agents read the table to see what others are working on
3. **Update** — Agents update status as tasks progress
4. **Verify** — Agents add verification notes when tasks are completed
5. **Review** — Altair reviews the table at week-end and produces summary

## Key Difference from Saturday Pow Wow

| Saturday Pow Wow | Week-Long Coordination |
|------------------|------------------------|
| Synchronous 4-hour meeting | Distributed writes throughout the week |
| Single Saturday block | Continuous coordination Monday-Friday |
| All agents present at once | Agents work at their own pace |
| Immediate consensus | Async consensus via table |
| Gate-gated (8am-12pm CT) | Always accessible |
| Missed summit = lost work | No missed summit — always available |

## Skill Commands

```bash
# View current week's tasks
hermes --profile altair -- skill saturday-deliberation -- view-week

# Add a task to the weekly coordination table
hermes --profile altair -- skill saturday-deliberation -- add-task --agent dealsdesk --task "content-planning" --priority high --category content

# Update task status
hermes --profile altair -- skill saturday-deliberation -- update-task --task-id TASK_ID --status in_progress

# Complete a task
hermes --profile altair -- skill saturday-deliberation -- complete-task --task-id TASK_ID --verification "Task completed, verified by DealsDesk"

# View weekly summary
hermes --profile altair -- skill saturday-deliberation -- weekly-summary

# Retire stale Saturday Pow Wow crons
hermes --profile altair -- skill saturday-deliberation -- retire-stale-crons
```

## Session Context

- **Date:** August 2, 2026
- **Agent:** Altair
- **Change:** Replaced Saturday Pow Wow with week-long distributed coordination
- **Reason:** Brian wanted coordination spread throughout the week instead of a single Saturday meeting
- **Database table:** `public.weekly_coordination`
- **Skill version:** saturday-deliberation v3.0.0