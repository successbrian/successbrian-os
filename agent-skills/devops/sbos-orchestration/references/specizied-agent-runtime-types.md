# Specialized Agent Runtime Types — Sep 13, 2026

## Agent Classification by Runtime Requirements

Different agents require different execution environments based on their function, interaction patterns, and resource needs.

### 1. Interactive Agents (Human-in-the-loop)
These agents require direct human interaction for decision-making, approvals, or complex reasoning.

- **Altair** (Sr VP)
  - Interactive Hermes agent
  - Manual oversight and strategic decisions
  - Scheduled cron jobs for background tasks
  - Owner of infrastructure/network marketing initiatives

- **Meghan CEO** 
  - KiloCode daemon with 60s heartbeat
  - Critical revenue decisions
  - Alert threshold optimization
  - Spending approval workflows

### 2. Daemon Agents (24/7 Polling)
These agents run continuously to monitor, hunt, or maintain systems.

- **DealsDesk**
  - Hermes agent running 24/7
  - Hardware deal hunting from eBay, CL, FB Marketplace
  - Constant polling for new listings
  - Resource intensive but essential for revenue generation

- **Oliabo Lead** (Unified)
  - Single Hermes agent replacing 13 profile variants
  - MLM lead management and downline tracking
  - Geo-configuration for all 13 pipeline variants
  - Unified gateway service

### 3. Specialized Workers (Event-Driven + Scheduled)
These agents perform specific functions with clear boundaries and intelligence growth.

#### Orchestrator Worker
- Redis pub/sub event listener + 15-minute heartbeat fallback
- Discovers ecosystem issues, scores findings, routes to appropriate workers
- Event-driven architecture for real-time response
- Hourly intelligence: finding→revenue correlation tracking

#### Executor Worker
- SSH/sudo on K11/Alpha/DL380 nodes
- Service restarts, config edits, patch applications, migration runs
- Proxmox VM provisioning on DL380/K11/Aoostar
- Ansible service deployment (PostgreSQL, Redis, Ollama, Hermes)
- Hourly intelligence: fix-pattern library building

#### Content Suite Worker
- SEO research (keywords, gaps, clusters, SERP tracking)
- Social strategy (X, LinkedIn, Threads, Bluesky, Mastodon)
- Video production (script→voiceover→visuals→edit→thumbnail→upload)
- Newsletter production (curate→segment→A/B→send)
- Podcast booking (find→pitch→book→clips→referral tracking)
- Community management (moderation, events, FAQ extraction, advocate tracking)
- Hourly intelligence: engagement tracking per topic/platform

#### Knowledge Curator Worker
- Intel ingestion (dumps → entities → taxonomy → second_brain)
- Contradiction resolution (cross-source, time-decay weighting)
- 14-day freshness cadence (re-verification of stale skills/docs)
- AnythingLLM maintenance (audit, index rebuild, embedding validation, storage optimization)
- Obsidian vault sync
- Hourly intelligence: entity graph building, source reliability tracking

#### Revenue Suite Worker
- Production pipeline monitoring (hourly revenue, deals, velocity)
- Alert engine (drops >20%, stalls >4h, zero-revenue hours)
- Affiliate/JV tracker (6+ programs, commission cascades, promotional calendars)
- Contact CRM (unified DB: leads/partners/affiliates/downline/vendors/press)
- Outreach scheduler (next-action engine, scheduled outreach)
- Revenue prediction from leading indicators
- Hourly intelligence: pipeline→revenue correlation, outreach timing optimization

## Runtime Type Summary

| Type | Characteristics | Examples | Resource Profile |
|------|----------------|----------|------------------|
| **Interactive** | Human-in-the-loop, decision-making, approvals | Altair, Meghan | Moderate CPU, memory for context |
| **Daemon** | 24/7 constant polling, resource intensive | DealsDesk, Oliabo Lead | High CPU/network, constant load |
| **Specialized Worker** | Event-driven + scheduled, bounded function | Orchestrator, Executor, Content Suite, Knowledge Curator, Revenue Suite | Variable load, intelligence growth |

## Migration Path from Legacy Profiles

### Before (Agentic Sprawl)
- 49 Hermes profiles
- 12+ systemd services
- Mixed runtime types in same agents
- No clear boundaries
- High resource waste
- Constant babysitting required

### After (Focused Specialization)
- 4 specialized Hermes agents (Altair, Meghan, DealsDesk, Oliabo)
- 5 specialized workers (Orchestrator, Executor, Content Suite, Knowledge Curator, Revenue Suite)
- Clear runtime type boundaries
- Reduced resource footprint (~5GB RAM saved)
- Hourly intelligence compounding
- Minimal babysitting required

## Implementation Guidelines

### When to Use Each Runtime Type

1. **Use Interactive Agents** when:
   - Human judgment is required for decisions
   - Spending approvals are needed
   - Complex strategic thinking is involved
   - Manual oversight of critical systems

2. **Use Daemon Agents** when:
   - Constant monitoring is essential (deal hunting)
   - 24/7 availability is required for revenue generation
   - The function cannot tolerate downtime
   - Resource cost is justified by continuous value

3. **Use Specialized Workers** when:
   - The function has clear boundaries and inputs/outputs
   - Event-driven or scheduled execution is sufficient
   - Intelligence growth through repetition is beneficial
   - Resource efficiency is desired
   - The function can be automated with verification

### Intelligence Growth Implementation

Each specialized worker should implement:
1. **Hourly learning cycle** (what was learned this hour)
2. **Pattern recognition** (recurring issues/solutions)
3. **Auto-optimization** (adjusting parameters based on outcomes)
4. **Knowledge persistence** (storing learnings in second_brain or dedicated tables)
5. **Fallback mechanisms** (graceful degradation when learning fails)

### Escalation Paths

All specialized workers escalate to:
- **Altair** for ≥90% confident decisions
- **Meghan** for critical revenue alerts (Revenue Suite only)
- **Brian** only for spending approvals (> $0)

This creates a clear decision hierarchy while maintaining agent autonomy.