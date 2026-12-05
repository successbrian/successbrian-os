# Specialized Agent Runtime Types — Sep 13, 2026

## Agent Classification by Runtime Requirements

Different agents require different execution environments based on their function, interaction patterns, and resource needs.

### 1. Interactive Agents (Human-in-the-loop)
These agents require direct human interaction for decision-making, approvals, or complex reasoning.

- **Altair** (Sr VP): interactive Hermes agent, manual oversight, strategic decisions, scheduled cron jobs.
- **Meghan CEO**: KiloCode daemon with 60-second heartbeat, critical revenue decisions, alert threshold optimization, spending approval workflows.

### 2. Daemon Agents (24/7 Polling)
These agents run continuously to monitor, hunt, or maintain systems.

- **DealsDesk**: hardware deal hunting from eBay, Craigslist, and Facebook Marketplace; constant polling; resource intensive but revenue-producing.
- **Oliabo Lead (unified)**: single Hermes agent replacing 13 profile variants; MLM lead management, downline tracking, and geo-configured pipelines.

### 3. Specialized Workers (Event-Driven + Scheduled)
These agents perform specific functions with clear boundaries and intelligence growth.

- **Orchestrator**: Redis pub/sub event listener plus 15-minute heartbeat fallback; discovers, scores, and routes findings.
- **Executor**: SSH/sudo, service management, Proxmox provisioning, Ansible deployment, and fix-pattern library.
- **Content Suite**: SEO, social, video, newsletter, podcast, and community outputs from one bounded worker.
- **Knowledge Curator**: intel ingestion, contradiction resolution, freshness checks, AnythingLLM maintenance, and Obsidian sync.
- **Revenue Suite**: pipeline monitoring, affiliate/JV tracking, contact CRM, outreach scheduling, and revenue prediction.

## Runtime Type Summary

| Type | Characteristics | Examples | Resource Profile |
|------|----------------|----------|------------------|
| Interactive | Human-in-the-loop, decision-making, approvals | Altair, Meghan | Moderate CPU/RAM, context-heavy |
| Daemon | 24/7 polling, constant monitoring | DealsDesk, Oliabo | High CPU/network, continuous load |
| Specialized worker | Event-driven or scheduled, bounded function | Orchestrator, Executor, Content, Knowledge, Revenue | Variable load, intelligence growth |

## Migration Path from Legacy Profiles

### Before (Agentic Sprawl)
- 49 Hermes profiles
- 12+ systemd services
- Mixed runtime types in the same agents
- No clear boundaries
- High resource waste and babysitting

### After (Focused Specialization)
- 4 specialized Hermes agents (Altair, Meghan, DealsDesk, Oliabo)
- 5 specialized workers (Orchestrator, Executor, Content Suite, Knowledge Curator, Revenue Suite)
- Clear runtime type boundaries
- Reduced resource footprint and hourly intelligence compounding

## Intelligence Growth Implementation

Each specialized worker should implement:

1. An hourly learning cycle.
2. Pattern recognition for recurring issues and solutions.
3. Auto-optimization based on measured outcomes.
4. Persistence in second_brain or dedicated tables.
5. Graceful fallback when learning or routing fails.

## Escalation Paths

- All workers route to Altair at >=90% confidence.
- Revenue Suite routes critical revenue alerts to Meghan.
- Brian is used only for spending approvals or breaking changes.
