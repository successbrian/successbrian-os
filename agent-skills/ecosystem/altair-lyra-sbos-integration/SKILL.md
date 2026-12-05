---
name: altair-lyra-sbos-integration
description: Deep integration patterns between Altair, Lyra, and SBOS.
version: 2026-09-20
tags: [integration, altair, lyra, sbos, a2a, health-monitoring, task-routing]
related_skills: [sbos-system-wiring, n8n-workflow-management, ecosystem-orchestration]
---

# Altair ↔ Lyra ↔ SBOS Deep Integration

Design and implement deep integration between Altair (core agent), Lyra (pipeline watchdog + SBOS automation), and SuccessBrian OS (infrastructure layer).

## Architecture (verified Sep 20 2026)

### Current Stack (Node Zero + K11/Alpha)
- **A2A Hub**: Node Zero (100.118.196.66:18087), 15 agents registered, JSON-RPC 2.0
- **Altair**: K11/Alpha (100.118.53.47), orchestrator role, via `altair_a2a_bridge.py`
- **Lyra**: Pipeline monitor + 15min health on Alpha, custom Python modules
- **SBOS Services**: `successbrian-os-aggregator`, `successbrian-os-ingester`, `successbrian-svc`, `a2a-agent-bridge`
- **n8n**: Node Zero bare-metal systemd on port 5678, SQLite at `/root/.n8n/database.sqlite`

### Key Components
| Component | Location | Role |
|-----------|----------|------|
| `a2a_hub.py` | Node Zero | JSON-RPC 2.0 message bus |
| `altair_a2a_bridge.py` | K11/Alpha | Altair's A2A connection |
| `lyra_pipeline_monitor.py` | Alpha | 30-min health + routing cycles |
| `lyra_router.py` | Alpha | Issue classification + targeted routing |
| `lyra_sbos.py` | Alpha | Lyra ↔ SBOS agent registration/logging |
| `goal_metrics.py` | Alpha | KPI measurement → issue generation |
| `a2a-agent-bridge.py` | Alpha | Connects dealsdesk/real-estate/oliabo-lead to A2A |
| `successbrian-svc` | Alpha | Redis → Telegram delivery |

### Gamma Node (rented EPYC, shared-tenancy)
- **Tailscale IP**: 100.97.109.65 (node-gamma), ACTIVE per `tailscale status`
- **Access**: Tailscale-only — NO SSH key on k11-alpha, known_hosts empty, SSH auth fails
  (publickey,gssapi-keyex,gssapi-with-mic,password — all rejected). Only connectivity is
  via Tailscale tsproxy/ssh routes. To deploy anything to gamma, you need the SSH key
  configured on k11-alpha OR use the OpenClaw gateway.
- **OpenClaw gateway**: k11-alpha :18789 routes to gamma's 17 InstantlyClaw agents.
  Gamma agents are reachable via the gateway, not direct SSH.
- **Security**: UNTRUSTED shared space (2,497 tenants, one UID). gamma_fleet PG credential
  is exposed in plaintext across gamma. The BROKEN_AND_MISSING audit (2026-10-23) flags
  "GAMMA PATH DARK + RESCUE STALLED" as P0 — no gamma_fleet connection at sweep time,
  12 session archives + both DB archives still on gamma, credential unrotated (42 files).
  Rotation is the standing first-order security action.
- **BROKEN_AND_MISSING P0 items**: gamma-fleet-rotation, gamma-transfer-finish
  (assigned to Chief Ecosystem Build Officer and Chief People Enrichment Officer respectively)
- **Current work**: 17 InstantlyClaw scraping/enrichment agents running
- **150B deployment**: DeepSeek REAP 150B Q4 needs ~85GB RAM. Gamma is UNTRUSTED — writing
  model weights to a box where 2,497 other tenants share a UID is a security risk. The
  model must be downloaded from HuggingFace before it can run. No existing model on gamma
  confirmed. Verify gamma RAM/CPU specs before attempting deployment (specs not documented).

### Registered A2A Agents (15)
altair, dealsdesk, mavity-zero, meghan-alpha, oliabo-drjerry-zoom, oliabo-edina, oliabo-followup, oliabo-lead, oliabo-mentor, real-estate-intel, real-estate-lead, trafficstreemz, vera, watchdog-node-zero, lyra

## Node Echo Status
**NOT BUILT.** Any integration design must target Node Zero as the sole operational A2A hub. Node Echo is a future target only. Do not design for Node Echo.

## Integration Patterns

### 1. A2A Hub ↔ Task Queue
- `altair_intake.py` creates tasks in `public.action_items`
- Tasks should carry `agent_id` for A2A agent targeting
- Health check via A2A hub `/agents/list` before assignment
- Heartbeat loss → auto-reassignment

### 2. Lyra Router → Second Brain Auto-Tagging
- `lyra_router.route_issue()` writes to both `knowledge_bridge` AND `second_brain`
- Tags: `[category, "lyra", "auto-generated"]`
- Enables pattern detection in future cycles

### 3. Unified Health State
- `ecosystem_central.system_health_state` table (proposed)
- Each checker upserts on `component`
- Single consumer → alerts only on transitions

### 4. Second Brain → Task Generator
- Daily cron queries `second_brain` for critical/urgent/untagged entries
- Auto-creates action items via `altair_intake.py`
- Prevents knowledge from being write-only

## Pitfalls

### A2A Hub Location
- NEVER assume Node Echo is the hub — it's not built
- Verify A2A hub is reachable at `100.118.196.66:18087` before designing
- Altair's bridge already handles reconnection; don't duplicate

### Lyra Router Classification
- Lyra NEVER broadcasts to `'all'` — Brian's mandate
- `lyra_issue_routing` table maps categories → target agents
- Default fallback is `["altair"]` if category not found

### Second Brain Consumption
- `access_count` starts at 0 for new entries
- Use `access_count` to prevent re-processing in task-generator cron
- Tags are arrays (`text[]`) — use `&&` operator for array containment

### n8n vs HWQ Boundary
- Simple tasks → `successbrian_os.high_volume_work_queue` (Initiative 14)
- Complex workflows → n8n on Node Zero (Initiative 16)
- NEVER put simple shell/sql/http tasks in n8n

## Verification
- Check A2A hub reachability: `curl -X POST http://100.118.196.66:18087/ -d '{"jsonrpc":"2.0","method":"agents/list",...}'`
- Verify Lyra health: `systemctl is-active lyra-pipeline-monitor.service lyra-15min-health.service`
- Check SBOS services: `systemctl list-units --type=service --state=running | grep successbrian`
- Inspect registered agents: query A2A hub `/agents/list`
- Second Brain health: `psql -d altair -c "SELECT count(*) FROM second_brain WHERE access_count = 0"`

## References
- `references/altair-lyra-integration.md` — Full integration design doc