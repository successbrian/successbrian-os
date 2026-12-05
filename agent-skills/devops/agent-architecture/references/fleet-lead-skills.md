# Fleet Lead Management Skills — Reference

## Skills Matrix for Fleet Lead Agents

A fleet lead agent manages N sub-agents. It needs these skills beyond domain-specific ones:

### Orchestration: kanban-orchestrator
- Decompose fleet tasks into parallel work streams
- Route work to the right sub-agent by profile name
- Fan-out/fan-in patterns (research → synthesize)
- "Don't execute, delegate" rule with infrastructure fix exception
- Goal-mode cards for long-running sub-agent tasks
- Recovery: reclaim, reassign, change model for stuck workers

### Monitoring: ecosystem-orchestration
- Daily rhythm and check-in cadence (every 4 hours)
- Triage council awareness (Altair, Meghan, Mavity, Lyra)
- Agent health monitoring via A2A hub heartbeat
- Knowledge bridge cross-pollination
- Saturday deep-dive ecosystem health checks

### Delegation: brain-delegation
- Verification protocol: delegate → wait → verify with real data → close or re-dispatch
- Provider escalation chain (DeepSeek → KiloCode → Gemini → Ollama)
- Discrepancy tracking when sources conflict
- Delegation decision matrix (which issue type goes to which brain)

### Communication: a2a-protocol
- A2A hub registration and heartbeat (120s TTL)
- Message routing between sub-agents
- JSON-RPC 2.0 format for all inter-agent communication
- `agents/register`, `agents/heartbeat`, `message/send`, `message/poll`

### Architecture: agent-architecture
- Standard profile structure (SOUL.md, config.yaml, skills/, cron/)
- Systemd service patterns for gateway daemons
- A2A hub wiring and DB connections

### Provisioning: agent-provisioning
- Bootstrap new sub-agents from scratch
- Profile creation, identity files, cron jobs, A2A registration
- Reviving dormant agents
- Parallel deployment of multiple scouts

## Fleet Lead Provisioning Checklist

After provisioning a fleet lead, load these skills:
1. `kanban-orchestrator` — task routing and decomposition
2. `ecosystem-orchestration` — health monitoring and daily rhythm
3. `brain-delegation` — verification and escalation
4. `a2a-protocol` — inter-agent communication
5. `agent-architecture` — building new sub-agents

Then add fleet-specific cron jobs:
- Fleet health check (every 4h) — check A2A hub for sub-agent status
- Fleet delegation cycle (every 6h) — review pending tasks, delegate unclaimed ones

## Oliabo Lead Fleet (Jul 2026)

Active on A2A hub:
- oliabo-lead (k11-alpha) — fleet commander
- oliabo-drjerry-zoom (k11-alpha) — Zoom event driver
- oliabo-edina (K11-ALPHA) — city scout
- oliabo-fresno (alpha) — city scout

Bridge-managed but not on hub:
- oliabo-followup — follow-up / engagement
- oliabo-mentor — mentor / coaching

Offline:
- oliabo-duluth (successbrian)
- oliabo-mankato (k11-alpha)

On disk, not on hub (gateways may not be running):
oliabo-atlanta, oliabo-chicago, oliabo-denver, oliabo-detroit, oliabo-influencer, oliabo-marketing, oliabo-minneapolis, oliabo-nashville, oliabo-phoenix, oliabo-portland, oliabo-rochester, oliabo-rochester-scout, oliabo-seattle, oliabo-worthington.

## Key Gap Identified

Oliabo-followup and oliabo-mentor are bridge-managed but NOT registered on the A2A hub. They need `agents/register` + heartbeat to appear on the hub and receive directives from Oliabo Lead.