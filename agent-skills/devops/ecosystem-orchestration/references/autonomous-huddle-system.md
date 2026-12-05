# Autonomous Cross-VP Huddle System

**Created:** 2026-08-09
**Context:** Session where Brian requested autonomous enrichment-specialist huddles with all domain VPs

## Overview

The autonomous cross-VP huddle system runs without Brian's manual initiation. Enrichment Specialist serves as the left anchor (the specialist improving) and meets with each domain VP on the right (the VP with needs). The goal: improve ecosystem enrichment output to match each domain's specific requirements.

## Architecture

### Core Tables
- `public.autonomous_huddle_schedule` — Recurring schedule definitions (cron + templates)
- `public.huddle_sessions` — Session tracking with focus/goals
- `public.huddle_messages` — Deliberation rounds via A2A
- `public.huddle_agreements` — Extracted agreements
- `public.goals/projects/tasks` — SBOS work items created from agreements
- `altair.knowledge_bridge` — Notifications to Altair + agents

### Key Function
```sql
start_cross_vp_huddle(
    p_left_agent TEXT,        -- e.g., 'enrichment-specialist'
    p_right_agent TEXT,       -- e.g., 'oliabo-lead'
    p_focus TEXT,             -- Session focus
    p_left_agent_goal TEXT,   -- Optional, auto-generated from domain
    p_right_agent_goal TEXT,  -- Optional, auto-generated from domain
    p_initiated_by TEXT       -- 'brian' | 'autonomous'
) RETURNS UUID
```

## Current Schedule (as of 2026-08-09)

| Right Agent | Frequency | Days | Time | Next Run |
|-------------|-----------|------|------|----------|
| oliabo-lead | 0 9 * * 1,2,4,5 | Mon,Tue,Thu,Fri | 9:00 AM | 2026-08-10 09:00 |
| gotbackup | 0 9 * * 1,2,4,5 | Mon,Tue,Thu,Fri | 9:00 AM | 2026-08-10 09:00 |
| real-estate-lead | 0 9 * * 1,2,4,5 | Mon,Tue,Thu,Fri | 9:00 AM | 2026-08-10 09:00 |
| onetrade | 0 9 * * 1,2,4,5 | Mon,Tue,Thu,Fri | 9:00 AM | 2026-08-10 09:00 |
| dealsdesk | 0 9 * * 1,2,4,5 | Mon,Tue,Thu,Fri | 9:00 AM | 2026-08-10 09:00 |
| lynked-up | 0 9 * * 1,2,4,5 | Mon,Tue,Thu,Fri | 9:00 AM | 2026-08-10 09:00 |
| vera | 30 7 * * * | Daily | 7:30 AM | 2026-08-10 07:30 |

**Total:** 13 huddles/week (6 VPs × 4 days + 1 VP daily)

## Timing Strategy

Aligned with Brian's Crew 2 schedule (Mon/Tue/Thu/Fri 7:30am-4pm):
- **6:00 AM** — Master health check (morning mode)
- **6:30 AM** — Daily report script
- **7:30 AM** — Vera autonomous huddle (daily, avoids 6am stack)
- **9:00 AM** — 6 VPs autonomous huddles (during Crew 2 shift)
- **4:30 PM** — Master health check (evening mode)

No 6am process stack. All processes have breathing room.

## Autonomous Huddle Executor

**Script:** `/home/successbrian/scripts/autonomous_huddle_executor.py`
**Cron:** `*/15 * * * *` (every 15 minutes)

### Flow
1. Check `autonomous_huddle_schedule` for due runs (`next_run_at <= NOW()`)
2. For each due schedule:
   - Call `start_cross_vp_huddle()` → creates `huddle_sessions` entry
   - Run 3 deliberation rounds via A2A:
     - Round 1: Left agent speaks → right agent
     - Round 2: Right agent responds → left agent
     - Round 3: Left agent synthesizes
   - Extract agreements from messages → `huddle_agreements`
   - Create SBOS goals/projects/tasks from agreements
   - Flag Altair via `knowledge_bridge` (target: altair, urgency: important)
   - Update `last_run_at` and `next_run_at` (+6h for old schedule, cron-based for new)

### Deliberation Prompts
Each round sends structured prompts to agents via A2A with:
- Session focus
- Left agent goal / Right agent goal
- Round number (1-3)
- Agent-specific perspective

### SBOS Output per Session
- 1 Goal (source: 'autonomous_huddle', priority: 'high')
- 2 Projects (one per agent, lead_agent = agent)
- 2 Tasks (one per project, worker_type: 'analyst')

## First Run Results (2026-08-09 05:46-05:49 CDT)

| Metric | Count |
|--------|-------|
| Autonomous sessions completed | 8 |
| SBOS goals created | 8 |
| SBOS projects created | 16 |
| SBOS tasks created | 16 |
| Altair notifications sent | 8 |
| Schedules updated | 8 |

## Knowledge Bridge Notifications

Each session generates:
1. **Huddle Started** — to both agents + altair + meghan-alpha (routine)
2. **Autonomous Huddle Complete — Review Required** — to altair (important)

Altair reviews: goals, projects, tasks, A2A deliberation transcripts, and approves/redirects.

## Adding New VP Pairs

```sql
INSERT INTO public.autonomous_huddle_schedule (
    left_agent, right_agent, frequency_cron,
    focus_template, left_goal_template, right_goal_template,
    max_rounds, enabled
) VALUES (
    'enrichment-specialist', 'new-vp',
    '0 9 * * 1,2,4,5',  -- or '30 7 * * *' for daily
    'Improve ecosystem enrichment with New VP needs',
    'Align enrichment with New VP targeting and qualification',
    'Provide New VP targeting, quality thresholds, domain requirements',
    3, true
);
```

## Disabling a Schedule
```sql
UPDATE public.autonomous_huddle_schedule SET enabled = false WHERE right_agent = 'vp-name';
```

## Integration Points

- **A2A Hub** — Deliberation messages via `message/send`
- **Knowledge Bridge** — Notifications via `altair.knowledge_bridge`
- **SBOS** — Goals/projects/tasks via public tables
- **Huddle System** — Sessions via public.huddle_*
- **Master Health Check** — Mode-aware (saturday-deep includes huddle prep)
- **Lyra** — Monitors systemd/cron health of executor

## Known Limitations

1. Deliberation is simulated (A2A sends prompts but agents don't yet auto-reply with structured positions) — currently logs prompts as messages
2. Agreement extraction is template-based — needs LLM integration for real synthesis
3. No conflict resolution if both agents propose contradictory requirements
4. No automatic task prioritization across sessions

## Future Enhancements

- [ ] Real agent deliberation via A2A with structured response format
- [ ] LLM-based agreement extraction from conversation transcripts
- [ ] Cross-session agreement synthesis (detect patterns across VPs)
- [ ] Auto-prioritization of tasks by revenue impact
- [ ] Integration with Meghan CEO dream cycle for strategic alignment