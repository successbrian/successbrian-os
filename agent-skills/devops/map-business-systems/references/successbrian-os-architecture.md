# SuccessBrian OS Architecture Reference

Cross-system mapping compiled from AnythingLLM, PostgreSQL, OpenClaw sessions, and node configurations (2026-07-25).

## Mavity Stack

The unified OS layer that SuccessBrian OS runs on.

| Component | Role | Location |
|-----------|------|----------|
| PostgreSQL (ecosystem_central) | Primary database | K11 Alpha (100.118.53.47:5432) |
| Redis | Mavity message queues | Node Zero (100.118.196.66:6379) |
| Ollama | Local LLM inference | K11 Alpha (localhost:11434) |
| AnythingLLM | Knowledge bases, RAG | K11 Alpha (localhost:3001) |
| OpenClaw Gateway | Agent execution, orchestration | K11 Alpha (localhost:18789) |
| n8n | Workflow automation | Node Zero |
| LiteLLM | LLM routing/proxy | Node Zero |
| A2A Hub | Agent-to-agent communication | Node Zero (100.118.196.66:18087) |

## Node Topology

| Node | Tailscale IP | Public IP | Identity | Role |
|------|-------------|-----------|----------|------|
| Alpha (K11) | 100.118.53.47 | - | GMKtec K11 | Meghan Alpha, OpenClaw, agent execution |
| Bravo (K11) | TBD | - | GMKtec K11 (~Jul 4) | Training & inference, no OpenClaw |
| F1 (Acer Veriton) | ? | - | 16GB DDR4 | Pure AI inference |
| F2-F3 (ASUS PRIME) | TBD | - | i5-7600K, 16GB | AI inference |
| F4 (Dell OptiPlex) | 100.74.113.109 | - | i5-7600, 32GB | **POWERED DOWN** |
| F5-F8 (Dell/HP) | TBD | - | Various | AI inference |
| Mantis-1 (Dell 9020 Micro) | TBD | - | 8GB DDR3L | Scraper (MSV Playwright) |
| Mantis-2 (Dell 9020 USFF) | TBD | - | 8GB DDR3 | Scraper |
| Mantis-3 (Custom) | TBD | - | i7-4790, GTX 980 | GPUaaS |
| Node Zero (Hostinger) | 100.118.196.66 | 82.29.155.117 | KVM-4 (4 vCPU, 16GB) | Orchestration hub |
| Node Gamma (AWS) | 100.80.211.33 | (AWS) | InstantlyClaw (64 vCPU, 125GB) | Persistent agent army |

## Delegation System

The project management layer for SuccessBrian OS.

- **File:** `/home/agents/workspace/scripts/delegation.py` (395 lines)
- **DB tables:** `tasks`, `delegation_workers`, `delegation_worker_types`, `delegation_log`, `deliberation_tasks`, `gamma_tasks`
- **Worker types (7):** developer, scout, writer, analyst, monitor, fixer, orchestrator
- **Active workers (3):** meghan-fixer-1, meghan-writer-1, meghan-monitor-1
- **CLI:** create / list / claim / done / workers / register

## Goals → Projects → Tasks (Active)

**Goal 1:** Optimize Gamma connectivity to Alpha
- Project 1: Reroute Gamma workers to direct Tailscale path (COMPLETED)
- Project 2: Kill Node Zero SSH tunnel post-migration (PLANNING)

**Goal 2:** Fix slow PostgreSQL queries on people_unified
- Project 3: Kill zombie queries + add name index (COMPLETED)

## Paperclip → SuccessBrian OS Mapping

| Paperclip Feature | SuccessBrian OS Equivalent | Status |
|-------------------|---------------------------|--------|
| Goals → Projects → Tasks | `goals` → `projects` → `tasks` tables | ✅ Built |
| Agent team (CEO + employees) | Meghan Alpha + worker agents | ✅ Partially built |
| Dashboard | None yet | ❌ Missing |
| Budget governance | None yet | ❌ Missing |
| Chat threads per project | None yet | ❌ Missing |
| Organizational charts | Delegation worker types (7 roles) | ✅ Partially built |
| CEO role | Meghan Alpha / Lyra | ✅ Built |
| Decomposition agent | Lyra (decomposition agent, maintainer) | ✅ Built |
| Workflow organizer | Lyra (heartbeat-based) | ✅ Partially built |

## Key Conversations (OpenClaw Sessions)

- Brian: "paperclip... I'm trying to replace it with successbrianos"
- Brian: "goals -> projects -> tasks, similar to paperclip, we need successbrianos to replace paperclip harness in our ecosystem"
- Brian: "Meghan, like a CEO of paperclip, you are the CEO of SuccessBrianOS"
- Brian: "Lyra is your assistant, and she is the 'decomposition agent' and maintainer of successbrianos"
- Brian: "on the successbrian os dashboard, I want to see the entire flow of the 'intel scraps' to enriched, to fully developed new leads"
- Brian: "in the successbrianos, there should be a chat thread for each project, agents post to and I reply"
- Brian: "each time Lyra heartbeats, she needs to look at a lot of things. she needs to be the workflow organizer of successbrianos"

## AnythingLLM Workspace

- Workspace 2 = "SuccessBrian Ecosystem" — auto-indexed via weekly summaries
- Auth header references "Paperclip Vision v2.0.0"

## SSH Access to Node Zero

Node Zero (100.118.196.66) is reachable via Tailscale. SSH access has two known issues:

1. **Tailscale SSH host key not registered** — `tailscale ssh` fails with "No ED25519 host key is known for srv1485029.tail957751.ts.net." The host key must be registered in the Tailscale coordination server. Workaround: use regular `ssh` with host key check disabled.
2. **SSH key not authorized on Node Zero** — The key at `~/.ssh/id_ed25519` (successbrian@K11-ALPHA) is not in Node Zero's `aiprofits.2025` user authorized_keys. Password auth is also disabled.

**Working access pattern:**
```bash
# Get the host key first (optional, for known_hosts)
ssh-keyscan -t ed25519 100.118.196.66

# Connect with host key check disabled
ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null aiprofits.2025@100.118.196.66 'hostname'

# Or add to known_hosts permanently
ssh-keyscan -t ed25519 100.118.196.66 >> ~/.ssh/known_hosts
ssh aiprofits.2025@100.118.196.66 'hostname'
```

See `openclaw-infrastructure` skill's "SSH Access to Node Zero" section for the full troubleshooting guide.