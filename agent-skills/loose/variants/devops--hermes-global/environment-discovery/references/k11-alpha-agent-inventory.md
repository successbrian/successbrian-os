# K11-Alpha Agent Inventory (2026-06-08)

Reference inventory for the K11-Alpha (Node Alpha) node, produced by the
environment-discovery pipeline.

## Node Identity
- **Hostname:** K11-ALPHA
- **Tailscale IP:** 100.118.53.47
- **LAN IP:** 10.0.0.81/24

## Agents — Currently Running

| Agent | Type | Process | Service |
|-------|------|---------|---------|
| **Altair** (me) | Hermes chat | `hermes chat` (foreground) | N/A (session) |
| **Meghan Alpha** | Council Chair/CEO | Conceptual role | N/A (A2A via ecosystem) |
| **Lyra** | OpenClaw + Hermes hybrid | `lyra_agent.py` | `lyra-agent.service` |
| **Oliabo Edina Gateway** | Hermes Gateway | N/A (service) | `hermes-gateway-oliabo-edina.service` |
| **Edina Prospector** | OpenClaw 24/7 | `edina_agent.py` | `edina-prospector.service` |
| **Vera (Enricher)** | Python daemon | `vera_agent.py` | Background process |
| **Edina Site API** | FastAPI | `api.py` | Background process |

## Hermes Profiles Available (dormant)
`dealdesk`, `dead-mlm`, `monetizer`, `pc-refurbish`, `realesate`,
`tax-liens`, `trading-bot`

## Foxtrot Fleet (from ecosystem_central.ai_machines)

13 nodes planned, 4 tiers based on GPU capability:

**Towers (full-height PCIe — can take A2000 with bracket swap):**
| Node | Machine | CPU | RAM | Notes |
|------|---------|-----|-----|-------|
| F1 | Acer Veriton | ? | ? | Needs specs added |
| F2 | ASUS B250M-C | i5-7600K | 16GB | Pre-existing AI node |
| F3 | ASUS B250M-C | ? | ? | Pre-existing, needs specs |
| F11 | OptiPlex 5050 MT | i5-7500 | 8GB | MT form factor |

**SFF with x16 LP slot (A2000 12GB compatible):**
| Node | Machine | CPU | RAM | Notes |
|------|---------|-----|-----|-------|
| F5 | HP Z240 SFF #1 | i7-7700 | 16GB | Best pairing for A2000 |
| F6 | HP Z240 SFF #2 | i7-7700 | 16GB | Same as F5 |
| F7 | HP ProDesk 400 G7 #1 | i5-10500 | 8GB | Fastest CPU cores, bump RAM |
| F8 | HP ProDesk 400 G7 #2 | i5-10500 | 8GB | Same as F7 |
| F9 | HP ProDesk 400 G7 #3 | ? | ? | Won at auction |
| F10 | OptiPlex 9020 SFF | i5-4590 | ? | Haswell, lowest ROI for GPU |

**SFF needing RAM + configuration:**
| Node | Machine | CPU | RAM | Notes |
|------|---------|-----|-----|-------|
| F4 | Dell SFF/mini | ? | ? | Needs SSD |
| F12 | OptiPlex 5050 SFF #1 | i5-6500 | 4GB | Needs 16GB min |
| F13 | OptiPlex 5050 SFF #2 | i5-6500 | 4GB | Needs 16GB min |

**Tailscale:** Only F4 (foxtrot4, 100.74.113.109) currently online.
**K11-Alpha (this box):** GMKtec K11 — Ryzen 7840HS, 32GB DDR5, OCuLink port
for eGPU. Functions as orchestration + inference hub.

## Infrastructure Services
| Service | Port | Purpose |
|---------|------|---------|
| AnythingLLM | 3001 | Document/knowledge base |
| PostgreSQL | 5432 | Relational database |
| OpenClaw Gateway | 18789 | Agent-to-agent messaging |

## Key Listeners
- `*:18789` — OpenClaw Node.js gateway
- `localhost:3001` — AnythingLLM
- `localhost:5432` — PostgreSQL
- `tailscale0:100.118.53.47` — Tailscale mesh

## Search Patterns Used
```bash
ps aux | grep -i hermes | grep -v grep
ps aux | grep -iE 'openclaw|agent|gateway|worker' | grep -v grep
systemctl list-units --type=service --state=running | grep -iE 'hermes|openclaw|oliabo|lyra|agent|bot'
ls ~/.hermes/profiles/
ls ~/.openclaw/workspace/*/IDENTITY.md
lsof -i -P -n | grep LISTEN
```
