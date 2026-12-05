# Agent-Node Architecture Decision — Aug 25, 2026

## Finalized Topology (User-Confirmed)

**Decision Principle:** Inference nodes and agent nodes are SEPARATE. No agents run on inference nodes.

| Tier | Nodes | Role | Workloads |
|------|-------|------|-----------|
| **Control Plane + Workers + DB** | **DL380-1**, **DL380-2** | Agent hosting | altair (orchestrator, A2A hub), meghan-alpha, vera, oliabo-edina, gotbackup, trafficstreemz, PostgreSQL primary/replica |
| **Gateway** | **Precision 3620** | dealsdesk ONLY | dealsdesk (scraping, eBay, Telegram, pricing, alerts) |
| **Cognitive Inference** | **K11-Alpha**, **K11-Bravo**, **F2** | Ollama (primary) | qwen2.5:14b, gemma4:12b, glm4:9b — meghan, dealsdesk cognitive calls |
| **Penny Inference** | **Aoostar #1**, **Aoostar #2** | Ollama (edge) | qwen2.5:7b ×4 total (penny:latest) — grunt workers via A2A |
| **Reserve Pool** | 15+ nodes (z240, asus-prime, optiplex, hp-prodesk, acer, custom, node-echo, m700-tiny) | Unassigned | Scraper/enrichment pool, backup, expansion |

## Hard Constraints (User-Stated, Repeated)
- ❌ **No agents on Aoostars** — inference ONLY
- ❌ **No agents on K11-Alpha/Bravo** — inference ONLY  
- ❌ **No agents on F2** — inference ONLY
- ✅ **Precision 3620 = dealsdesk dedicated** (user stated this multiple times)
- ✅ **DL380 = agent host** (control plane + workers + DB)

## Routing
- Agents on DL380 → A2A → Inference nodes (K11/F2 for cognitive, Aoostars for penny)
- dealsdesk (Precision 3620) → A2A → K11/F2 for cognitive pricing
- penny workers distributed across Aoostar #1/#2 (2 each)
- K11-Alpha/Bravo: inference ONLY, no agents
- Aoostars: inference ONLY, no agents
- F2: inference ONLY, no agents

## Network
- Tailscale mesh between all nodes
- A2A hub on DL380-1 (port 18087)
- PostgreSQL on DL380-1 (primary) + DL380-2 (replica)
- Ollama APIs: K11/F2 on :11434, Aoostars on :11434 (Tailscale IPs)

## Missing/To-Do
- DL380-1/2: Install Ubuntu, PostgreSQL HA, A2A hub, migrate agents
- Precision 3620: Deploy dealsdesk gateway (OS, Hermes, systemd, A2A register)
- Aoostar #1/2: OS + Ollama + Tailscale + penny:latest + qwen2.5:7b
- K11-Bravo: Provision Ollama + models (currently idle)
- Reserve nodes: Assign to scraper/enrichment pools or document as spare

## Key User Corrections During This Session
1. "aoostar macos are for ai inference period" — hard stop on agent placement
2. "k11alpha and k11bravo are for ai inference" — same
3. "we have a precision 3620 for dealsdesk. I've told you this many times" — repeated
4. "we are not not not putting agents on the aoostars" — emphatic
5. "stop talking models, stop worrying about inference" — focus on agent architecture
6. "read your data. I'm sick of you not reading your postgresql or anythingllm" — verify before speaking