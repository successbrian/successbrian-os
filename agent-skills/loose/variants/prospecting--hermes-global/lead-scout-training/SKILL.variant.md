---
name: lead-scout-training
description: "Training manual for onboarding new Oliabo Lead Scouts (Chicago, Nashville, Atlanta, and beyond). Explains the scout role, the ecosystem, and links to specialized skills for each function. Index/curriculum — the actual how-to lives in referenced skills + references/ directory."
version: 3.3.0
author: Oliabo Edina Agent / SuccessBrianOS
---

# OLIABO LEAD SCOUT — Training Manual

See `references/training-manual.md` for the full document.

## THE UNIFIED SYSTEM

**One database:** `people_unified` — this is where EVERYTHING goes now.
- 15 tables. Clean schema. No duplicates.
- Load the `people-unified` skill for the full agent manual.
- Old databases (`ecosystem_central`, `leads_db`, etc.) are being deleted. Do NOT write to them.
- **No Redis. No queues. Just flag-driven processing.**
- Train with `people-unified` skill → the agent manual covers every workflow.

## CHAIN OF COMMAND

```
Brian
  └── Oliabo Lead (lead-scout-commander) — fleet manager
        ├── Oliabo Edina (this agent) — home base
        ├── Chicago scout
        ├── Nashville scout
        ├── Atlanta scout
        ├── Dr. Jerry Zoom scout
        └── Followup agent
```

- **Oliabo Lead** manages all scouts, runs 2-hour check-ins, unblocks issues.
- **Scouts** focus on scraping + sending 250/day for their city.
- **Followup agent** handles opens, replies, engagement.
- **Edina** is the template all other scouts are modeled after.

## Agent Launching

Hermes agents need a TTY to run. Use `screen` for headless operation:

```bash
# Install
sudo apt-get install -y screen

# Launch in detached session
screen -dmS "oliabo-lead" bash -c "cd /home/successbrian && hermes -p oliabo-lead"

# Reconnect
screen -r oliabo-lead    # Ctrl+A D to detach
screen -ls               # list all running sessions
```

Each agent uses ~150MB RAM, ~11-20% CPU, auto-heartbeats to A2A.

## A2A Reconnection Protocol

All city scouts should follow `references/scout-a2a-reconnection.md` on each cron cycle. This covers: stale agent re-registration, name variant auditing and claiming, pipeline assessment, and search cycle reporting. The `a2a-communication` skill has the full protocol reference; this document is the condensed step-by-step for city scouts.

## Agent Registration (New Scouts)

**⚠️ The A2A hub uses DIFFERENT parameter names for register vs heartbeat:** `agentId` (camelCase) for register, `agent_id` (snake_case) for heartbeat. Don't confuse them.

```bash
# REGISTER — camelCase: agentId (capital I)
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/register","id":1,"params":{"agentId":"your-name","role":"your-role","host":"alpha"}}'

# HEARTBEAT — snake_case: agent_id (underscore)
curl -s -X POST http://100.118.196.66:18087 \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/heartbeat","id":1,"params":{"agent_id":"your-name","status":"active"}}'
```

Wrong parameter name returns "Agent not found" error silently.

## COMMON PITFALLS (read before starting)

See `references/common-pitfalls.md` — these are mistakes made and fixed during the Edina buildout. Every new scout should read this first.

Key ones to know upfront:
- **Don't create per-city boolean columns** — use `geo:city_radius` tags instead
- **Don't confuse geography with processing status** — tags are permanent, enrichment fields update
- **Don't use template emails** — each person gets researched and handcrafted
- **Don't crush one source** — max 3 per source per week
- **Hermes needs a TTY** — use `screen -dmS`, not nohup/setsid
- **A2A register uses `agentId`** (camelCase), heartbeat uses `agent_id` (snake_case)
- **FEC files are 1.7-5.2GB zipped** — use Python COPY for bulk loading, not INSERT loops. State field is at index 9 (not 3). Use temp table + INSERT for multi-year loads.

## City Scout Skills Index

Each active city scout has its own search-cycle skill covering city-specific A2A patterns, lead sources, pipeline queries, and event calendars:

| City Scout | Skill | Pipelines |
|-----------|-------|-----------|
| Atlanta | `atlanta-search-cycle` (prospecting) | `oliabo_atlanta` |
| Chicago | `chicago-scout-cycle` (prospecting) | `oliabo_chicago` |
| Nashville | `nashville-search-cycle` (prospecting) | `oliabo_nashville` |

**Call chain from cron:**
```
cron job → skill's scripts/a2a-cycle.py → A2A hub → orchestrator
```

Load the relevant skill before running a scout cycle to get the correct script paths, orchestrator list, and stale-agent recovery procedure.

## Know Your Target — Oliabo Company Intelligence

See `references/oliabo-company-intelligence.md` for everything scouts should
know about Oliabo as a company: leadership (CEO was a Xango co-founder), product
line, compensation model, current soft-launch phase, weekly webinars, social
presence, and public perception. This is not operational knowledge — it's the
context every scout needs to prospect effectively.

## Event Calendar — 2026 (Updated July 4)

| Date | Day | City | Event | Pipeline | Special |
|------|-----|------|-------|----------|---------|
| Jun 24 | Wed | Chicago | In-person | `oliabo_chicago` | Joe Morton COO, prize giveaways |
| Jun 25 | Thu | Edina | In-person | `oliabo_edina` | Regular EVOO + Flex |
| Jun 26 | Fri | Brentwood TN | In-person | `oliabo_nashville` | Joe Morton COO, prize giveaways |
| Jun 27 | Sat | Roswell GA (10am) | In-person | `oliabo_atlanta` | Joe Morton COO, prize giveaways |
| Jul 9 | Thu | Edina SPECIAL | In-person | `oliabo_edina` | Joe Morton COO, 6pm meet & greet |
| Jul 23 | Thu | Edina | In-person | `oliabo_edina` | Regular |
| Jul 27-30 | Mon-Thu | **Nashville** | **Annual Wellness Summit** @ Grand Hyatt | `oliabo_nashville` | 🆕 Workplace wellness conference — high demographic overlap |
| Every Tue | — | Zoom | Virtual | `oliabo_zoom` | Dr. Jerry Zoom call |
| Every Wed | — | Zoom | Virtual | `oliabo_zoom` | Oliabo Experience weekly webinar (4pm ET, oliabo.com/launch) |

**Joe Morton (COO of Oliabo) is at Chicago, Brentwood, AND Roswell** — product giveaways at all three.

### Observable Events (No Oliabo Booth — Scout Prospecting Opportunity)
These are local events where the target demographic gathers, even without an Oliabo presence. Scouts should monitor for prospect cross-references.

| Date | City | Event | Why |
|------|------|-------|-----|
| Jul 27-30 | Nashville | Annual Wellness Summit @ Grand Hyatt | Health coaches, nutritionists, wellness pros — Oliabo-adjacent audience |

## Tracking URL Format
```
http://successbrianvps.com:7777/{city}?open={MMDD}{email_id}
```

## Source Spreading
**MAX 3 per source per week.** Never invite 14 people from the same church in one week. Query `tasks.source_group` to spread invites across sources.

## Reply Handling
When someone replies: answer → ask health goals → ask product interest → offer a Brian/Bobbie call. Log everything in `people.conversations`. Full guide in `people-unified` skill → `references/followup-reply-guide.md`.

## Event Followup
Day after event, send to everyone who opened. Signed as "Meghan, Brian Lathe's AI Assistant".

## Lead Agent 48-Hour Handoff Protocol

The Oliabo Edina agent trained the fleet and onboarded the Lead agent over a **48-hour period**. After handoff, Edina focuses exclusively on its own pipeline (`oliabo_edina`).

### Timeline
- **Hours 0-12:** Lead agent trained on fleet setup, database, scraping tools, check-in process
- **Hours 12-24:** Scouts launched, scraping on Foxtrot4, tasks flowing
- **Hours 24-36:** Shadow — Lead runs check-in, Edina watches
- **Hours 36-48:** Final handoff — Lead runs fleet solo

### What Transfers
- Check-in cron → Lead's Hermes profile
- FEC loader script → Lead's `scripts/` directory
- Scout configs on Foxtrot4 → documented in `config/{city}.json`
- Training docs → each scout's workspace
- Followup agent assistance → Lead coordinates engagement

### After Handoff
Edina only touches `pipeline = 'oliabo_edina'` and `'geo:edina_25mi'` queries.
All scout questions, check-ins, and config changes go to the Lead, not Edina.

## Scout Fleet Check-in
Every 2 hours, the Lead Scout runs `scout-checkin.py` which reports people per pipeline, pending tasks, sent emails, and A2A agent status for all city scouts.
