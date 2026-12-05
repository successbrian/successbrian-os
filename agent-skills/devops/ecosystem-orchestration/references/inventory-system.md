# Master Inventory System — Single Source of Truth (Jul 24, 2026)

## Problem Solved
Infrastructure context was fragmented across files, conversations, and memories. Repeated reality checks on:
- Gamma ownership (rented vs owned)
- DL380 GPU specs and OS choice
- Hermes profile count (86 → 8 core)
- Model routing fallbacks
- Agent/service mappings

## Solution: `/home/successbrian/INVENTORY.md` + `/home/successbrian/inventory.py`

### File Locations
- **Markdown source of truth:** `/home/successbrian/INVENTORY.md`
- **CLI tool:** `/home/successbrian/inventory.py`

### Inventory Sections (Markdown Structure)

```markdown
# INVENTORY.md — Single Source of Truth (Updated: 2026-07-24)

## HARDWARE
### Owned
| Name | Role | CPU | RAM | GPU | Storage | OS | Status |
|------|------|-----|-----|-----|---------|----|--------|
| K11-Alpha | Primary Inference | 2x E5-2650 v2 | 192GB DDR3 | 4x RTX 3060 12GB | NVMe | Ubuntu 22.04 | ACTIVE |
| K11-Bravo | Secondary Compute | 2x E5-2650 v2 | 192GB DDR3 | TBD | NVMe | TBD | PROVISIONING |
| DL380-1 | GPU Compute #1 | 2x E5-2680 v2 | 256GB DDR3 | TBD by Brian | NVMe | TBD by Brian | ARRIVING |
| DL380-2 | GPU Compute #2 | 2x E5-2680 v2 | 256GB DDR3 | TBD by Brian | NVMe | TBD by Brian | ARRIVING |
| Xeon-Spare-1 | Parts/Replacement | 2x E5-2650 v2 | — | — | — | — | STORED |
| Xeon-Spare-2 | Parts/Replacement | 2x E5-2650 v2 | — | — | — | — | STORED |

### Rented
| Name | Provider | CPU | RAM | GPU Access | Status |
|------|----------|-----|-----|------------|--------|
| Gamma | Unknown (rented) | ? | ? | UNVERIFIED — run `ssh gamma_reverse "nvidia-smi"` | NEEDS VERIFICATION |
| VPS-LiteLLM | Hostinger KVM-4 | 4 vCPU | 8GB | None | PLANNED |

---

## HERMES PROFILES (86 total → 8 core active)
### Core Active (8)
| Profile | Role | Systemd Service | Gateway Port | Model |
|---------|------|-----------------|--------------|-------|
| altair | Infra VP, Orchestration | hermes-gateway-altair | 8080 | nemotron-3-super-120b |
| meghan-alpha | CEO, Router | openclaw-gateway | — | kilocode (Meghan) |
| mavity | Node Zero Peer | hermes-gateway-mavity (Node Zero) | 8081 | kilo-auto/free via :11436 |
| lyra | Healing/Watchdog | hermes-gateway-lyra | 8082 | deepseek-v4-flash |
| dealsdesk | Grading, Sourcing | hermes-gateway-dealsdesk | 8083 | kilocode |
| oliabo-lead | Pipeline Owner (9 cities) | hermes-gateway-oliabo-lead | 8084 | kilocode |
| real-estate-intel | Property Research | hermes-gateway-real-estate-intel | 8085 | kilocode |
| gotbackup | Audience/Content | hermes-gateway-gotbackup | 8086 | kilocode |

### Archived (78) — `~/.hermes/profiles/archive/2026-07-24-consolidation/`
- 9 Oliabo city profiles → consolidated into oliabo-lead
- 15 experimental/vibe-coded profiles
- 30+ dead profiles (no activity >14 days)
- 24 duplicate/legacy profiles

---

## AGENTS (Systemd Services)
| Agent | Profile | Systemd Service | A2A Registered | Status |
|-------|---------|-----------------|----------------|--------|
| Altair | altair | hermes-gateway-altair.service | altair | RUNNING |
| Meghan | meghan-alpha | openclaw-gateway.service | meghan-alpha | RUNNING |
| Mavity | mavity | hermes-gateway-mavity.service (Node Zero) | mavity-zero | RUNNING |
| Lyra | lyra | hermes-gateway-lyra.service | lyra | RUNNING |
| DealsDesk | dealsdesk | hermes-gateway-dealsdesk.service | dealsdesk | RUNNING |
| Oliabo-Lead | oliabo-lead | hermes-gateway-oliabo-lead.service | oliabo-lead | RUNNING |
| RealEstate-Intel | real-estate-intel | hermes-gateway-real-estate-intel.service | real-estate-intel | RUNNING |
| GotBackup | gotbackup | hermes-gateway-gotbackup.service | gotbackup | RUNNING |
| Vera | vera | hermes-gateway-vera.service | vera | STOPPED |
| DeadMLM | dead-mlm | hermes-gateway-dead-mlm.service | dead-mlm | STOPPED |

---

## MODELS — Routing Priority Chain
| Priority | Model | Provider | Context | Max Tokens | Status |
|----------|-------|----------|---------|------------|--------|
| 1 (Primary) | nvidia/nemotron-3-super-120b-a12b:free | KiloCode | 262K | 262K | ✅ ACTIVE |
| 2 | nvidia/nemotron-3-ultra-550b-a55b:free | KiloCode | 1M | 65K | ✅ Available |
| 3 | kwaipilot/kat-coder-pro-v2.5:free | KiloCode | 256K | 80K | ✅ Available |
| 4 | qwen2.5:7b (local) | Ollama (Gamma/K11) | 32K | 8K | ⚠️ Gamma unverified |
| 5 | inclusionai/ling-3.0-flash:free | KiloCode | 262K | 32K | ✅ Available |
| 6 | cohere/north-mini-code:free | KiloCode | 256K | 64K | ✅ Available |
| 7 | stepfun/step-3.7-flash:free | KiloCode | 262K | 262K | ✅ Available |
| 8 | kilo-auto/free | KiloCode (router) | 256K | Auto | ✅ Available |
| BLOCKED | poolside/laguna-*:free | KiloCode | 262K | 32K | ❌ 429 rate-limited |
| BLOCKED | deepseek/deepseek-v4-pro | DeepSeek | — | — | ❌ 402 Payment Required |

---

## NETWORK
| Connection | Type | Endpoint | Purpose |
|------------|------|----------|---------|
| gamma_reverse | SSH Reverse Tunnel | Gamma → Alpha | GPU access, LLM inference |
| A2A Hub | TCP | 100.118.196.66:18087 | Cross-machine agent mesh |
| Tailscale | Mesh VPN | 100.x.x.x | Node-to-node encrypted |
| Hermes Gateway (Altair) | HTTP | localhost:8080 | Altair profile |
| Hermes Gateway (Mavity) | HTTP | localhost:8081 | Mavity profile |
| Kilo Gateway | HTTP | localhost:11436 | Local kilo-auto/free routing |

---

## STORAGE
| Location | Type | Capacity | Purpose |
|----------|------|----------|---------|
| GotBackup | Cloud | 6TB | Encrypted backup, agent knowledge |
| /mnt/backup | Local Mount | — | Local backup staging |
| ~/.hermes | Local | — | Profiles, skills, logs, sessions |
| /home/agents/workspace | Shared | — | Agent scripts, configs, research |

---

## PIPELINES
| Pipeline | Owner | Status | Key Metrics |
|----------|-------|--------|-------------|
| Fresno (Oliabo) | Oliabo-Lead | CRISIS | 84,744 leads, 34K unprocessed, 5K pending SearXNG, 5K deep research pending |
| Real Estate | RealEstate-Intel | ACTIVE | Tax liens, mobile homes, fix/flip data |
| GotBackup | GotBackup | ACTIVE | Downline engagement, content intelligence |
| DealsDesk | DealsDesk | ACTIVE | $995 Node grading, SFF PC sourcing |
| Content | Blog/Social/SEO | PLANNING | Medium→Substack funnel |

---

## GAPS — Critical (10)
| ID | Gap | Owner | Blocker |
|----|-----|-------|---------|
| G-001 | Real Telegram bot token (BotFather) | Brian | Pyrogram script ready |
| G-002 | Gamma GPU verification (`nvidia-smi`) | Brian | Rented — may not expose GPU |
| G-003 | 7 P0 decisions review (Go/No-Go/Defer) | Brian | Pending-decisions.md |
| G-004 | DL380 GPU config (what GPUs, how many) | Brian | Arriving today |
| G-005 | DL380 OS (Ubuntu 22.04 vs Proxmox) | Brian | Arriving today |
| G-006 | K-11 Bravo specs and role | Brian | Unknown |
| G-007 | "Other machines" inventory | Brian | Unknown |
| G-008 | Evolution API (WhatsApp) deployment | VP Infra | VPS needed |
| G-009 | LiteLLM proxy config completion | VP Infra | Port 4000 |
| G-010 | Fleet monitoring (Prometheus/Grafana) | VP Infra | Unknown |

---

## DECISIONS — Pending Review (7 P0 = GO)
| ID | Decision | Authority | Status | Notes |
|----|----------|-----------|--------|-------|
| D-001 | Telegram Pyrogram automation | VP Infra | GO | Script ready, needs token |
| D-002 | Profile consolidation 86→8 | VP Infra | GO | Archive 78, keep 8 core |
| D-003 | Gamma SSH forward | VP Infra | GO | If GPU verified |
| D-004 | LiteLLM proxy port 4000 | VP Infra | GO | Nemotron Ultra primary |
| D-005 | 7-day Fresno outbound | VP Infra | GO | 1,000 regex-validated leads |
| D-006 | WhatsApp Evolution API | VP Infra | GO | Sole ingestion 14 days |
| D-007 | Survival watchdog 6hr cron | VP Infra | GO | 3-tier escalation |

---

## UPDATE PROCEDURES
1. **Hardware changes** — Edit INVENTORY.md HARDWARE section, run `inventory.py touch hardware`
2. **Profile changes** — Edit HERMES PROFILES section, run `inventory.py touch profiles`
3. **Model routing changes** — Edit MODELS section, run `inventory.py touch models`
4. **Gap resolution** — `inventory.py gaps` shows all, `inventory.py decision G-001 GO` marks resolved
5. **Decision logging** — `inventory.py decision D-001 GO` records Go/No-Go/Defer with timestamp

## CLI Usage
```bash
python3 inventory.py show              # Full inventory
python3 inventory.py show hardware     # Hardware only
python3 inventory.py gaps              # All open gaps
python3 inventory.py decision D-001 GO # Record decision
python3 inventory.py touch hardware    # Update timestamp
```