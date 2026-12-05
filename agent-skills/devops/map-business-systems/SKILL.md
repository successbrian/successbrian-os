---
name: map-business-systems
description: Map out all code and systems for a business platform like SuccessBrian OS or DealsDesk
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Map Business Systems

Use this skill when Brian wants to map out all code and systems for a business platform (like SuccessBrian OS or DealsDesk).

## Purpose

Brian treats SuccessBrian OS as a serious business system, just like DealsDesk. This skill maps out where all the code lives, what each system does, and how they connect.

## When to Use

- Brian asks "where does all our code live?"
- Brian wants to understand the full ecosystem
- Brian says "treat this like DealsDesk" — meaning it needs to be a serious business system
- New business campaigns launch (Oliabo, Got Backup, Neumi) and need infrastructure mapping

## How to Map

1. **Find all code locations:**
   - `/home/successbrian/` — Top-level scripts, references, data files
   - `/home/unified_people_pipeline/` — People enrichment pipeline (scrapers, services, scripts)
   - `/home/dealsdesk/` — DealsDesk business system (grading engine, pricing, hardware)
   - `/home/successbrian/.openclaw/` — OpenClaw agent config, workspace, credentials
   - `/home/people_enricher/` — Shared enrichment architecture (new)

2. **Identify each system's role:**
   - DealsDesk: Hardware grading, pricing, eBay integration
   - People Enricher: Shared enrichment fabric (MSV, holehe, maigret, vera, searxng)
   - Unified People Pipeline: Legacy people discovery and enrichment
   - OpenClaw: Agent orchestration, gateway, messaging
   - SuccessBrian OS: The overall OS layer — project management, goals, prerequisites

3. **Map dependencies:**
   - What feeds what
   - What services depend on what
   - What data flows between systems

4. **Identify gaps:**
   - What's missing
   - What's broken
   - What needs to be built

## Output Format

Produce a structured map:
- System name and location
- Purpose and role
- Key files and services
- Dependencies
- Status (running/broken/planned)
- Prerequisites for next phase

## References

- `references/successbrian-os-architecture.md` — Full SuccessBrian OS architecture reference (Mavity stack, node topology, delegation system, Paperclip→SuccessBrian OS mapping, key conversations)

## Multi-Source Intelligence Gathering Pattern

When mapping a business system, always cross-reference these sources in parallel:
1. **AnythingLLM workspaces** — knowledge bases, workspace names, RAG content, auth headers
2. **PostgreSQL databases** — table names, schemas, relationships, active data
3. **Node configurations** — SSH-accessible nodes, service lists, topology maps
4. **OpenClaw session logs** — conversation transcripts, agent decisions, user directives
5. **TOOLS.md / MAVITY.md** — node topology, service ports, credentials references

The richest mapping comes from combining all five sources. No single source tells the full story.

## SuccessBrian OS / Paperclip Relationship

SuccessBrian OS is Brian's custom project management and agent orchestration layer built to replace **Paperclip** (the open-source "zero-human AI company framework" at https://github.com/paperclipai/paperclip).

Paperclip provides: goals→projects→tasks hierarchy, agent team management (CEO + employees), budget governance, dashboard, and organizational charts. SuccessBrian OS replicates this structure on the Mavity stack.

**Key architecture:**
- **Mavity** = unified OS layer (PostgreSQL + Redis + Ollama + AnythingLLM + OpenClaw + n8n + LiteLLM + A2A Hub)
- **Node Zero** (Hostinger KVM-4, 100.118.196.66) = orchestration hub (Redis, n8n, LiteLLM, A2A Hub)
- **Node Alpha** (K11, 100.118.53.47) = Meghan Alpha, OpenClaw gateway, agent execution
- **Node Gamma** (AWS, 64 vCPU, 125GB RAM) = persistent agent army, Mavity queues only
- **Delegation system** (`/home/agents/workspace/scripts/delegation.py`) = project management layer with goals→projects→tasks in PostgreSQL

## Key Principle

SuccessBrian OS is a serious business system. Map it like one. Every system should have a clear role, clear dependencies, and clear prerequisites for the next phase. The delegation system and Mavity stack are the foundation — build on them, don't duplicate them.

## MANDATORY: Discover Before Building

**Before writing ANY new code, table, service, or script, exhaustively check what already exists.** This is not optional. Brian will call you out if you build new when existing could be upgraded.

### Pre-Build Checklist (run in this order):

1. **Check existing database tables:**
   ```sql
   SELECT table_schema, table_name FROM information_schema.tables
   WHERE table_name ILIKE '%<keyword>%' ORDER BY table_schema, table_name;
   \d public.<suspected_table>   -- check columns, indexes, FKs
   ```

2. **Check existing views:**
   ```sql
   SELECT table_schema, table_name FROM information_schema.views
   WHERE table_name ILIKE '%<keyword>%';
   ```

3. **Check existing services:**
   ```bash
   systemctl list-units --type=service | grep -i <keyword>
   ls /etc/systemd/system/*<keyword>*
   ```

4. **Check existing scripts:**
   ```bash
   find /home/agents/workspace /home/successbrian -name "*<keyword>*" -type f 2>/dev/null
   ```

5. **Check existing cron jobs:**
   ```bash
   crontab -l 2>/dev/null | grep <keyword>
   ls /etc/cron.d/*<keyword>*
   ```

### The Rule:

If something already exists that does even PART of what you need, **UPGRADE IT.** Add columns, extend views, modify the service. Do not create a parallel system. The ecosystem already has:
- `public.email_recipients` — outreach tracking (sent, opened, clicked, bounced)
- `public.link_click_events` — per-click event logging
- `public.agent_messages` — inter-agent message bus
- `public.vw_lead_email_tracking` — unified lead tracking view
- `pipeline.searxng_query_queue` — search pipeline queue
- `lead_scraper.oliabo_leads` — Oliabo lead database

These are the real systems. Extend them. New tables/services are your LAST resort, not your first instinct.

### Pitfall: The "Clean Slate" Fallacy

When you see a problem, your instinct will be to design a clean new solution from scratch. RESIST THIS. The existing tables have foreign keys, indexes, views, and integrations you can't see at first glance. Building new means:
- Orphaned data in two places
- Agents that don't know which table to use
- Brian asking "why did you build new when X already existed?"
- Extra systemd services consuming RAM on an already tight system (90Gi, 83Gi used)

**Real example (Jul 27, 2026):** Altair built `lead_scraper.tracking_events`, `tracking_service.py`, `tracking_dashboard.py`, and a systemd unit — all brand new. But `email_recipients` already tracked sent_at/opened_at/clicked_at/open_count/click_count per lead. `link_click_events` already logged individual clicks. `vw_lead_email_tracking` already aggregated everything. All that was needed: add `agent_id` and `channel` columns to `email_recipients`, make `campaign_id` and `lead_id` FKs nullable, and recreate the view. The new code was torn down and merged into existing in 30 minutes.