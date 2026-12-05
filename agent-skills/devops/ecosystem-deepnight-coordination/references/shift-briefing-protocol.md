# Agent Shift Briefing Protocol

Every agent starts every shift by reading the room. No copy-paste between TUIs. No waking up blind.

## Universal Shift Start

Every agent's 2am shift begins with:
```
python3 /home/successbrian/.hermes/profiles/altair/scripts/shift_briefing.py <agent-name> 6
```

This reads:
1. Dreams from all subscribed agents (last 6 hours) via `altair.get_shift_briefing()`
2. Unread knowledge bridge messages via `altair.universal_inbox`
3. Open questions assigned to this agent via `altair.question_engine`

## Subscription Model

Every agent subscribes to relevant agents in `altair.subscription_list`:

| Agent | Reads From | Count |
|-------|-----------|-------|
| altair | meghan, oliabo, dealsdesk, gotbackup, muncheye, blog, lyra | 7 |
| meghan | altair, dealsdesk, muncheye, oliabo, gotbackup | 5 |
| lyra | altair, meghan, dealsdesk, oliabo, gotbackup | 5 |
| oliabo | altair, meghan, gotbackup | 3 |
| gotbackup | altair, meghan, oliabo | 3 |
| dealsdesk | altair, meghan | 2 |
| muncheye | altair, blog-specialist | 2 |
| blog-specialist | altair, meghan, muncheye | 2 |

Leaf agents read fewer sources (don't need the full firehose). Coordinators read broader.

## Shift Cadence

2am: Full briefing (6-hour scope) — read everything since last night
3am: Urgent check only (1-hour scope) — check for critical knowledge bridge messages
4am: Urgent check + cross-agent handoffs (MunchEye→Blog Specialist)
5am: Urgent check + handoff prep

## Knowledge Bridge Urgency

Messages carry urgency levels:
- `routine`: Read at next shift start
- `important`: Read within 1 hour
- `critical`: A2A alert + immediate attention

## A2A Protocol

A2A is for urgent exceptions, not daily rhythm:
- "Pipeline is burning, help now" → A2A
- "Here's what I learned overnight" → knowledge_bridge, urgency=routine
- "I found a deal Brian needs to see NOW" → knowledge_bridge, urgency=critical + A2A
