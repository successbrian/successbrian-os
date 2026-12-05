# X11SSL-F Deployment Pattern

## Context
Built for a single Xeon server/workstation using the Supermicro X11SSL-F motherboard with Xeon E3-1230V6 in a rackmount case.

## Case Specification
The case must be a **2U or 4U rackmount server case**. The exact form factor (2U vs 4U) was given to someone else (Mavity/Meghan) — confirm with Brian before ordering. Do NOT assume tower compatibility. The X11SSL-F is Micro-ATX, not full-size ATX, and fits in standard rackmount cases.

**Status: 4U recommended — SC842TQ-665B confirmed by Gemini.**

## Chassis Harvesting Approach
Preferred approach: buy a Supermicro chassis, pull existing components, swap in desired parts, reuse PSU and fans. This was established in the X11SSL-F + E3-1230V6 build spec discussion with Gemini. The donor chassis determines what PSU and fans are available for reuse.

## Key Specs
- Motherboard: X11SSL-F (Micro-ATX, C232 chipset, DDR4-2400, IPMI 2.0 AST2400 BMC)
- CPU: Xeon E3-1230V6 (4C/8T, 72W TDP, no iGPU)
- RAM: DDR4-2400 ECC UDIMM, **64GB max (4x16GB)**, 4 slots — **32GB UDIMMs NOT supported** (CPU IMC hard limit on Kaby Lake)
- PSU: PWS-665-PQ (665W 80+ Bronze, fixed harness) for SC842TQ-665B
- Case: SC842TQ-665B (4U rackmount) — confirmed
- IPMI: AST2400 BMC (on -F version only)
- PCIe: 3.0 x8/x8/x4
- Storage: 1x1TB HDD baseline (SATA3)

## Role: Shared Ecosystem Infrastructure Layer
The X11SSL-F is a shared infrastructure layer — everything used by more than one domain/agent lives here. Penny is the anchor workload that keeps the machine alive 24/7; remaining capacity serves shared infrastructure services.

### Penny VM Allocation
| Resource | Amount |
|----------|--------|
| vCPUs | 4 (out of 8 threads) |
| RAM | 14 GB dedicated |
| Virtual Disk | ~30 GB |

### Shared Infrastructure Services (LXC)
| Service | RAM | Purpose |
|---------|-----|---------|
| n8n | <512 MB | Workflow automation |
| SearXNG | ~300 MB | Search aggregator |
| PostgreSQL+pgvector | 2-4 GB | Database backbone, vector storage |
| Nginx/Tailscale | <256 MB | Reverse proxy, VPN gateway |
| Proxmox hypervisor | ~1.5 GB | VM/LXC management |

### Host Services (not in LXC)
- Redis — caching/message queue
- A2A Hub — agent communication backbone
- LiteLLM — LLM routing/proxy

### Agents (running on Node Echo, host processes)
- Mavity — Hermes agent
- Lyra — custom watchdog

### Resource Budget (64GB locked)
| Resource | Total | Penny | Shared Infra | Free |
|----------|-------|-------|--------------|------|
| CPU threads | 8 | 4 vCPUs | ~3 threads | ~0-1 threads |
| RAM | 64 GB | 14 GB | ~2-3 GB | ~45-47 GB |
| Storage | 1 TB | ~30 GB | ~10 GB | ~960 GB |

### NOT on This Machine
- Entire DealsDesk agent (all sub-agents, code, non-shared resources) → Precision 3620 tower
- AnythingLLM → Precision 3620 tower

## Gemini Conversation Reference
The full spec reconstruction from Gemini is available in the conversation history. Key details from that conversation:
- 2U vs 4U trade-off analysis with acoustic and thermal profiles
- Supermicro chassis model candidates: SC523/SC823 (2U) and SC842/SC843 (4U)
- PSU candidates: PWS-665-PQ (665W 80+ Bronze, fixed harness) for SC842TQ-665B
- Fan modules: Nidec or Delta PWM with green/black quick-release housings
- Front panel: 16-pin Supermicro ribbon cable (native, no jumper adapters)
- **32GB UDIMMs NOT supported** — CPU IMC hard limit on Kaby Lake (8Gb die density max)

## Verification Checklist
1. Case form factor confirmed (2U rackmount or 4U rackmount — NOT tower)
2. Case spec confirmed from source (not assumed) — SC842TQ-665B (4U) confirmed
3. DDR4-2400 RAM specified (not 2666)
4. UDIMM modules only (RDIMM will not POST on X11SSL-F)
5. 64GB max (4x16GB) — 32GB UDIMMs will NOT POST
6. -F version selected (no iGPU, has IPMI BMC)
7. PSU wattage sufficient and rackmount-compatible — PWS-665-PQ (665W) confirmed
8. BIOS v3.0 or later supports E3-1230V6
9. Machine purpose defined: Shared ecosystem infrastructure layer with Penny anchor

## Common Mistakes
- **Assuming tower case:** X11SSL-F is Micro-ATX, goes in 2U/4U rackmount, not a desktop tower
- **Assuming mid-tower:** Even "mid-tower" is wrong — it's rackmount
- **Buying DDR4-2666:** Will downclock to 2400
- **Getting non-F version:** When IPMI/BMC is needed, must get -F
- **PSU mount incompatibility:** Rackmount cases may need specific PSU interface — verify before buying
- **Assuming RDIMM compatibility:** X11SSL-F + C232 strictly requires UDIMM. RDIMM and LRDIMM will fail to POST.
- **Assuming 32GB UDIMMs work:** CPU IMC hard limit on Kaby Lake — 32GB UDIMMs will NOT POST. Max is 64GB (4x16GB).
- **Skipping machine purpose:** Don't build the spec without defining what the machine will do. The X11SSL-F is a shared ecosystem infrastructure layer with Penny as the 24/7 anchor workload.