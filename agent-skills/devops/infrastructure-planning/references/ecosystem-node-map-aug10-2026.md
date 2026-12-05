# Ecosystem Node Map — Aug 10, 2026 (Final)

20 nodes tracked in `ecosystem_central.public.inv_builds` with `is_active_utility=true`.

## How To Track Nodes

All ecosystem nodes live in `inv_builds`:
- `build_stage = 'DEPLOYED'` — live node
- `is_active_utility = true` — ecosystem, not build-to-flip
- `spec_json` — CPU, RAM, disk, GPU, form, model
- `assigned_workloads` — JSONB array of {workload, components[], source, note}
- `missing_components` — JSONB array of parts still needed
- Status: ACTIVE, READY, PENDING_INSTALL, PENDING_DRIVE, PARTS_PARTIAL, BUILDING

Master query:
```sql
SELECT build_name, status, spec_json->>'cpu', spec_json->>'ram',
       assigned_workloads->0->>'workload'
FROM inv_builds WHERE is_active_utility = true ORDER BY id;
```

## Current Fleet (Aug 10, 2026 — Final)

| ID | Node | CPU | RAM | Role |
|----|------|-----|-----|------|
| 8 | dl380-1 | 2x E5-2670 V2 40T | 128GB DDR3 | Postgres ALL + AnythingLLM |
| 9 | dl380-2 | 2x E5-2670 V2 40T | 128GB DDR3 | Real Estate DB server |
| 10 | precision-3620 | Xeon E3-1220 V5 | 16GB | DealsDesk + Vera + commerce scrapers |
| 11 | m700-tiny | i3-6100T 2C/4T | 12GB | Playwright scraper |
| 12 | k11-alpha | Ryzen 9 8945HS | 90GB | Inference (post-evac) |
| 13 | k11-bravo | Ryzen 9 8945HS | 90GB | Inference |
| 14 | z240-1 | i7-7700 4C/8T | 16GB | Oliabo Lead (lead+followup+email+Zoom) |
| 15 | z240-2 | i7-7700 4C/8T | 16GB | 18 city scouts |
| 16 | asus-prime-1 | i5-7600K 4C/4T | 16GB | Waydroid fleet |
| 17 | asus-prime-2 | i5-7600K 4C/4T | 16GB | Infrastructure services |
| 18 | optiplex-5050-1 | i5-7600 4C/4T | 8GB | Vibe-coded website hosting |
| 19 | optiplex-5050-2 | i5-7600 4C/4T | 8GB | Content factory (video/audio/landing/email) |
| 20 | hp-prodesk-1 | i5-10500 6C/12T | 8GB→64GB | Enrichment pipeline (post-RAM Aug) |
| 21 | hp-prodesk-2 | i5-10500 6C/12T | 8GB→64GB | City scouts (post-RAM Aug) |
| 22 | hp-prodesk-3 | i5-10500 6C/12T | 8GB→64GB | AnythingLLM + infra + video rendering |
| 23 | acer-veriton | i7-6700 4C/8T | 8GB | Blog + SEO research |
| 24 | custom-i7-4790 | i7-4790 4C/8T | 16GB DDR3 | WordPress hosting (LEMP) |
| 25 | hp-prodesk-g4 | i7-6700 4C/8T | 8GB | Social + publishing |
| 26 | optiplex-5050-3 | i5-7500 4C/4T | 24GB | Enrichment pipeline (temp, moves to ProDesk #1) |
| 27 | node-echo | Xeon E3-1230V6 | 64GB ECC | PARTS_PARTIAL: Altair + ecosystem |
| 28 | aoostar-maco-1 | Ryzen 7 8845HS 8C/16T | 24GB LPDDR5X | Edge Inference (penny, glm4, gemma4, llama3.3) |
| 29 | aoostar-maco-2 | Ryzen 7 8845HS 8C/16T | 24GB LPDDR5X | Edge Inference (penny, glm4, gemma4, llama3.3) |

Zero unassigned machines. Every node has a role.

## GPU Reality

**No dedicated GPUs in the fleet.** All CPU-only or integrated.
- K11-Alpha/Bravo: Radeon 780M integrated (verified `lspci` — Phoenix3 only)
- **Aoostar MACO 1/2: Radeon 780M (12 CUs, RDNA 3, 16GB VRAM + 16-32GB UMA)**
- Node Echo: No GPU. PCIe x16 empty. RTX 3060 never acquired.
- DL380s: Matrox G200 integrated (basic display only)

## Drive Inventory

19 total on hand:
- 11x 128GB M.2 SATA (6 allocated, 5 free)
- 3x 120GB SATA III SSD (spares)
- 2x 256GB SSD (ProDesk #1-2)
- 2x 340GB SSD (ProDesk #3 + OptiPlex 5050-3)
- 1x 1TB HDD (DL380 #1 supplemental)

**Aoostar MACO 1/2: 1× M.2 2280 NVMe slot each (empty — need 1TB+ SSD)**

## Key Decisions (Aug 10)
- **DL380 #1 → permanent DB server** (1.92TB enterprise SSD upgrade Sep)
- **DL380 #2 → Real Estate DB** (separate domain)
- **Redis fully purged** — A2A only for all inter-agent comms
- **leads_db dropped** — 98 tables consolidated into ecosystem_central
- **Procurement Pipeline v2.0** — 34 scraper targets, automated daily sync

## Aoostar MACO Bring-Up (Aug 22, 2026)

Two GEM12 series mini PCs added to fleet as edge inference nodes (IDs 28, 29).
- **Specs per unit:** Ryzen 7 8845HS/7840HS/8745HS (8C/16T), 24GB LPDDR5X-6400 (soldered), Radeon 780M (12 CUs, 16GB VRAM + 16-32GB UMA), 2× 2.5GbE + 2× USB4, 1× OCuLink SFF-8612 (PCIe 4.0 x4), 1× M.2 NVMe (empty)
- **Role:** Penny cluster nodes 3-4 (qwen2.5:7b, glm4:9b, gemma4:12b, llama3.3:70b-q4)
- **TDP:** Performance mode (65-70W), UMA Frame Buffer 32GB
- **Network:** Tailscale mesh, Ollama API on 0.0.0.0:11434, A2A registration as `inference_worker`
- **Bring-up artifacts:** `/home/agents/workspace/aoostar_maco_bringup.sh`, `/home/agents/workspace/AOOSTAR_MACO_BRINGUP_CHECKLIST.md`, `/home/agents/workspace/AOOSTAR_MACO_HARDWARE_INBOUND_2026-08-22.md`
