# Oliabo Agent Handoff Protocol

## Overview

Three-agent pipeline: Oliabo Lead → Oliabo Followup → Oliabo Mentor → Brian (VIP)

**No handoff is implicit.** Every status change requires an explicit A2A notification.

## Mechanism

`successbrian_os.outbox` table (source_agent → target_agent with message_type, subject, body).

## Rules

1. Every pipeline status change requires an outbox message
2. Every handoff creates a task in `pipeline.tasks` with `assigned_to` set to the next agent
3. Every touchpoint is logged in `successbrian_os.engagement_events`
4. No orphan status changes — status update + outbox message must happen together

## Pipeline Status Progression

| Status | Meaning | Triggers |
|--------|---------|----------|
| `suspect` | Initial lead | Oliabo Lead discovery |
| `prospect` | Contactable, not yet engaged | Lead qualification |
| `engaged_prospect` | Has shown engagement → Followup takes over | Email reply, Zoom attendance, event attendance |
| `customer` | Purchased → Mentor takes over | Sale completed |
| `distributor` | Signed up → Mentor takes over | Distributor signup |
| `lost_sale` | No engagement 30+ days | Followup timeout |

## A2A Routing

The A2A agent bridge (`/home/successbrian/scripts/a2a-agent-bridge.py`) manages all three Oliabo agents:
- `oliabo-lead` (lead-enricher, host: k11-alpha)
- `oliabo-followup` (followup, host: k11-alpha)
- `oliabo-mentor` (mentor, host: k11-alpha)

Supervisors: altair, meghan-alpha, mavity-zero, supervisors.

## Engagement Events Table

```sql
CREATE TABLE successbrian_os.engagement_events (
    id SERIAL PRIMARY KEY,
    person_id UUID NOT NULL REFERENCES public.people_people(person_id),
    event_type TEXT NOT NULL,
    event_data JSONB DEFAULT '{}',
    source_agent TEXT NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
```

Indexes on `person_id`, `source_agent`, `created_at`.