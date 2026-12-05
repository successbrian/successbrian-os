# AOOSTAR MACO (GEM12 Series) — Hardware Inbound Log

**Created:** Aug 22, 2026
**Status:** Delivered — Awaiting Bring-Up
**Workspace:** Hardware Fleet (ID 9)
**Nodes:** 2 (aoostar-maco-1, aoostar-maco-2)

---

## Purchase Details
- **Source:** Aoostar Official / AliExpress
- **Price:** ~$320-359 barebone each (GEM12 series)
- **Order Date:** 2026-08-XX
- **Tracking:** <numbers>
- **Seller:** Aoostar / Tianjin Tianchuang

---

## Confirmed Specs (Per Unit — 2 Units Total)

| Spec | Value |
|------|-------|
| **Form Factor** | Mini PC (130 × 130 × 60 mm, 653g) |
| **CPU** | Ryzen 7 8845HS / 7840HS / 8745HS (8C/16T, up to 5.1 GHz, Ryzen AI NPU on 8845HS) |
| **iGPU** | **AMD Radeon 780M** (12 CUs, RDNA 3, up to 2700 MHz, 16GB dedicated VRAM) |
| **RAM** | **24GB LPDDR5X-6400** (soldered, **non-upgradable**) |
| **Max UMA VRAM** | 16-32GB (780M 128-bit bus cap) |
| **Storage** | 1× M.2 2280 NVMe slot (empty, user-installed) |
| **Network** | **2× 2.5GbE RJ45** (Intel I226-V) + **2× USB4** (40Gbps) |
| **OCuLink** | **1× Native OCuLink SFF-8612** (Direct PCIe 4.0 x4) |
| **Video** | 1× HDMI 2.1, 1× DisplayPort 1.4 |
| **USB** | 2× USB 3.2 Gen 2, 2× USB 2.0 |
| **Power** | 120W DC brick (19V/6.32A) |
| **TDP Modes** | Silent (45-54W), Balance (54-65W), Performance (65-70W) |
| **BIOS VRAM** | UMA buffer selectable 2GB → 32GB |

---

## Fleet Role

| Node | Hostname | Primary Role | Secondary Role |
|------|----------|--------------|----------------|
| 1 | `aoostar-maco-1` | Edge Inference (penny, glm4:9b, gemma4:12b) | Ollama API for A2A agents |
| 2 | `aoostar-maco-2` | Edge Inference (penny, glm4:9b, gemma4:12b) | Ollama API for A2A agents |

---

## Inventory Compatibility Notes

- **OCuLink SFF-8612** — enables eGPU attachment (GPD G1, EXP GDC, etc.) for future GPU expansion
- **Dual 2.5GbE** — matches K11/K12/EVO-X1 networking; iperf3 baseline target 2.2 Gbps
- **LPDDR5X soldered** — no RAM upgrades possible; 24GB fixed per node
- **780M 16GB dedicated VRAM + 16-32GB UMA** — supports 1-2 penny instances per node
- **USB4 40Gbps** — can attach NVMe storage or eGPU docks
- **TDP switch (BIOS/physical)** — allows power tuning for thermal management

---

## Phase 1 Role

- **Primary workload:** Local LLM inference (penny cluster nodes 3-4)
- **Models:** qwen2.5:7b (penny), glm4:9b, gemma4:12b, llama3.3:70b-q4
- **API exposure:** Ollama on 0.0.0.0:11434 + Tailscale mesh
- **A2A registration:** aoostar-maco-1, aoostar-maco-2 as inference_worker

---

## Phase 2+ Repurpose Plan

- **If Strix Halo (8060S) nodes arrive:** Repurpose as scraper/worker nodes (CPU inference only)
- **OCuLink eGPU:** Attach RTX 4070/4080 for GPU-accelerated inference
- **USB4 storage:** Attach 4-8TB NVMe for model cache / dataset storage
- **Network:** Promote to 10GbE via USB4-to-10GbE adapter if needed

---

## Bring-Up Script

**Location:** `/home/agents/workspace/aoostar_maco_bringup.sh`
**Usage:** `sudo bash aoostar_maco_bringup.sh <1|2>`

---

## Verification Targets

| Metric | Target |
|--------|--------|
| penny (qwen2.5:7b) tokens/sec | 13-16 t/s |
| glm4:9b tokens/sec | 15-20 t/s |
| gemma4:12b tokens/sec | 10-14 t/s |
| Ollama API latency (local) | <100ms |
| Tailscale mesh latency | <5ms (LAN) / <50ms (WAN) |
| Power draw (idle) | ~11W |
| Power draw (inference load) | 55-65W |

---

## Fleet Tracking (inv_builds)

```sql
SELECT build_name, status, build_stage, spec_json->>'cpu' as cpu, spec_json->>'ram' as ram
FROM inv_builds 
WHERE build_name LIKE 'aoostar-maco%';
```

| build_name | status | build_stage |
|------------|--------|-------------|
| aoostar-maco-1 | PENDING_INSTALL | PENDING_INSTALL |
| aoostar-maco-2 | PENDING_INSTALL | PENDING_INSTALL |

---

## Missing Components (Tracked in DB)

- [ ] 1TB+ NVMe SSD × 2
- [ ] Ubuntu 24.04 install × 2
- [ ] Tailscale mesh join × 2
- [ ] Hermes gateway service × 2

---

## Related Documents

- **Bring-Up Checklist:** `AOOSTAR_MACO_BRINGUP_CHECKLIST.md`
- **Bring-Up Script:** `aoostar_maco_bringup.sh`
- **General Pattern:** `references/mini-pc-edge-bringup.md`