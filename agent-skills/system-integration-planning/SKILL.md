---
name: system-integration-planning
description: Plan email/n8n/SBOS integrations with verification.
author: altair
version: 1.0.0
category: ecosystem
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# System Integration Planning

## Purpose
Analyze existing outreach/email/sms systems, identify integration gaps, propose architectures, and create phased implementation plans for email outreach, n8n workflows, and SBOS tracking with verification steps.

## When to Use
- When asked to analyze existing email/outreach systems for improvements
- When planning to integrate n8n workflows with existing tracking infrastructure
- When designing phased roll-outs for system integrations
- When user wants concrete, actionable plans over theoretical discussions
- When timing constraints (like 6am-2pm local send windows) are specified

## Operating Principles
1. **Fix > Discover > Ask** (Brian's mandate): Act on operational fixes at ~80% confidence
2. **Real business execution only**: Never suggest synthetic/fake data or theoretical approaches
3. **Time-zone aware**: Respect user's 6am-2pm local time preference for email sends
4. **SBOS-first tracking**: All engagement metrics should flow through SBOS goal tracking
5. **Event-specific focus**: Pay attention to bi-weekly Edina and weekly DrJerryZoom events when relevant
6. **No n8n on this node**: Remember user corrected that n8n is on node zero (k11-alpha), not the current session node

## Process
### 1. System Analysis
- Examine existing email sending mechanisms (scripts, SMTP configurations)
- Review tracking infrastructure (open pixels, link wrapping, endpoints)
- Audit database schemas for outreach, tracking, goals, funnels
- Check current cron jobs and scheduling mechanisms
- Validate authentication and credential management

### 2. Gap Identification
- Document missing tracking (no open pixels, no link wrapping)
- Identify timing issues (sends outside 6am-2pm window)
- Note orchestration gaps (cron-driven vs workflow-driven)
- Flag security issues (hardcoded passwords, secrets in scripts)
- Measure current volume vs capacity limits

### Architecture Proposal
- **Layer 1**: Ensure tracking infrastructure is connected (pixel + link wrapping)
- **Layer 2**: Modify senders to inject tracking before sending
- **Layer 3**: Build n8n workflows for orchestration (scheduled sends, engagement aggregation)
- **Layer 4**: Define funnels in DB for progression tracking
- **Layer 5**: Implement SBOS goal roll-ups and velocity event integration

### Altair/Lyra/SBOS Three-Layer Architecture Pattern (Verified Sep 2026)
For deep agent ecosystem integration, implement this proven three-layer control plane:
- **Control Plane (SBOS)**: Durable orchestration via `successbrian_os.tasks`, `public.goals`, `public.initiatives` - single source of truth for workflow execution
- **Scout/Decision Layer (Altair)**: Opportunity scouting, pattern recognition, goal creation - writes to `public.second_brain` and `altair.knowledge_bridge`  
- **Orchestration/Execution Layer (Lyra)**: Issue classification, agent routing, workflow execution - consumes from knowledge_bridge, writes to second_brain for audit trail
- **Communication**: A2A hub on Node Zero (100.118.196.66:18087) for agent-to-agent handoffs
- **Verification**: All writes include provenance tags, timestamps, and expire after 30-90 days per second-brain rules

### 4. Phased Roll-out Planning
- Phase 1: Connect existing tracker (inject tracking, fix auth)
- Phase 2: Add time-zone gating to sending
- Phase 3: Build core n8n workflows (send orchestrator, engagement aggregator)
- Phase 4: Define funnels and event registration systems
- Phase 5: Implement SBOS goal integration and optimization
- Phase 6: Add multi-country/timezone support as needed

### 5. Verification Plan
- After each phase, run specific SQL checks to verify:
  - Opens/clicks > 0 in email_recipients
  - Funnel entries progressing correctly
  - SBOS goal metrics updating
  - Send volume within time windows
- Include rollback procedures for each phase

## Key Files to Examine
- `/home/successbrian/scripts/outreach_sender.py` - main sender with queue/system
- `/home/agents/workspace/tracking_service.py` - port 8090 tracking service
- `/home/successbrian/.hermes/profiles/oliabo-lead/` - oliabo-lead profile/cron/scripts
- Database schemas: `ecosystem_central.public.*`, `people_unified.people.*`, `people_unified.people.emails`
- n8n compose: `/home/successbrian/docker-compose-n8n.yml` (on k11-alpha)

## User Preferences Embedded
- **NO synthetic leads**: All analysis and plans assume real business execution only
- **Timing**: 6am-2pm local time window for all email sends
- **Events**: Bi-weekly Edina and weekly DrJerryZoom are primary focus when relevant
- **Tracking**: All engagement must be measurable through SBOS goals
- **Location**: n8n is on node zero (k11-alpha), never start on current session node
- **Action over theory**: Prefer concrete, executable plans over architectural discussions

## Output Format
When completing this type of work, produce:
1. Gap analysis table (what's missing/broken)
2. Architecture diagram description (layers and responsibilities)
3. Phased roll-out plan with concrete actions per phase
4. Verification SQL queries for each phase
5. List of files to modify/create
6. Open questions for user clarification
7. Risk assessment and mitigation strategies

## Safety Notes
- Never modify production sending credentials without explicit permission
- Always test tracking with small volumes before full roll-out
- Preserve existing suppression lists and opt-out mechanisms
- Maintain throttle rates to protect sender reputation
- Keep hardcoded secrets out of scripts - use environment variables