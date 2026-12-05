# AMD EPYC 9004 (Genoa/Bergamo) Platform Procurement Reference — July 2026

## Platform Overview

**Socket:** SP5 (LGA-6096)  
**Memory:** 12-channel DDR5-4800 per socket (RDIMM, 3DS RDIMM)  
**PCIe:** Gen5 x128 lanes per socket  
**TDP Range:** 225W-400W (Genoa), 320W-400W (Bergamo)  
**Launch:** Nov 2022 (Genoa), June 2023 (Bergamo) — mature used/refurb market forming

### CPU Tiers (July 2026 Market Position)

| Model | Cores/Threads | Base/Boost | L3 Cache | TDP | xByte Sale Price | Best For |
|-------|---------------|------------|----------|-----|------------------|----------|
| EPYC 9754 (Bergamo) | 128C/256T | 2.25/3.1 GHz | 256MB | 360W | ~$4,500 | Max density inference |
| EPYC 9654 (Genoa) | 96C/192T | 2.4/3.7 GHz | 384MB | 360W | ~$4,200 | Balanced perf/$ |
| EPYC 9554 (Genoa) | 64C/128T | 3.1/3.75 GHz | 256MB | 360W | **$2,999** | **Value sweet spot** |
| EPYC 9474F (Genoa) | 48C/96T | 3.6/4.1 GHz | 256MB | 360W | ~$3,200 | High freq, fewer cores |
| EPYC 9374F (Genoa) | 32C/64T | 3.85/4.3 GHz | 256MB | 320W | ~$2,500 | Low core count, high freq |

**Key Insight:** Bergamo (9700 series) = cloud-native, 128C, lower per-core perf. Genoa (9100-9600) = HPC/enterprise, higher per-core. For llama.cpp/vLLM inference with 4-6 GPUs, Genoa 9554/9654 balance core count and clock.

---

## Dell PowerEdge R7615 (1-Socket) vs R7625 (2-Socket) vs HPE DL385 Gen11 (2-Socket)

### Dell PowerEdge R7615 — Single Socket
- **Form Factor:** 2U rack
- **CPU:** 1x EPYC 9004 (up to 128C)
- **Memory:** 12x DDR5 slots, 3TB max (12x 256GB 3DS RDIMM)
- **Storage:** 8x or 12x 2.5" SFF (SAS/SATA/NVMe)
- **PCIe:** 6x PCIe Gen5 x16 (3x full-height, 3x low-profile)
- **GPU Support:** Up to 6x DW GPU (300W each) or 6x SW GPU
- **PSU:** 2x 700W-1600W redundant
- **Target Config:** 1x 9554, 256GB DDR5 (4x64GB), 4x 3.84TB NVMe, 4x RTX 6000 Ada / A100
- **Est. Price (refurb):** $12,000-15,000

### Dell PowerEdge R7625 — Dual Socket ⭐ PRIMARY TARGET
- **Form Factor:** 2U rack
- **CPU:** 2x EPYC 9004 (up to 256C total)
- **Memory:** 24x DDR5 slots, 6TB max (24x 256GB 3DS RDIMM)
- **Storage:** 24x 2.5" SFF (NVMe/SAS/SATA), 2x rear NVMe
- **PCIe:** 12x PCIe Gen5 x16 (6 per CPU) — **critical for 4-6 GPU attach**
- **GPU Support:** Up to 6x DW GPU (300-600W each)
- **PSU:** 2x 1100W-2800W redundant
- **Target Config:** 2x 9554/9654, 512GB DDR5 (8x64GB), 8x 3.84TB NVMe, 4-6x GPU
- **Est. Price (refurb):** $18,000-25,000

### HPE ProLiant DL385 Gen11 — Dual Socket Alternative
- **Form Factor:** 2U rack
- **CPU:** 2x EPYC 9004/9005 (up to 256C total)
- **Memory:** 24x DDR5 slots, 6TB max
- **Storage:** 36x SFF (E3.S NVMe support), 2x rear
- **PCIe:** Gen5, up to 8x DW GPU
- **PSU:** 2x 800W-1600W
- **Target Config:** 2x 9554, 512GB DDR5, 8x NVMe, 4-8x GPU
- **Est. Price (refurb):** $20,000-28,000

---

## Vendor Price References (July 2026)

### xByte Technologies (Authorized Dell Refurbished)
- **R7615 Product Page:** `https://www.xbyte.com/products/r7615/`
- **R7625 Product Page:** `https://www.xbyte.com/products/r7625/`
- **CPU Upgrade Pricing (sample):**
  - EPYC 9554 (64C): $2,999 (was $4,499)
  - EPYC 9654 (96C): $4,199 (was $6,299)
  - EPYC 9634 (84C): $3,899
  - EPYC 9474F (48C): $3,199
- **Warranty:** 1-3 year available, Dell recertified
- **Lead Time:** 3-10 business days typical

### Secondary Market (eBay / Refurbished)
| Vendor | Notes |
|--------|-------|
| ServerMonkey | Large inventory, check eBay store |
| TechMikeNY | eBay store, NY-based, good for East Coast |
| NewServerLife | eBay/website, competitive pricing |
| ByteStock | UK-based, ships globally |
| The IT Bay / CDW / SHI | New/remfg, higher price, better warranty |

**eBay Search Patterns (Saved Searches):**
- `"PowerEdge R7625" "EPYC" DDR5`
- `"PowerEdge R7615" "EPYC" DDR5`
- `"DL385 Gen11" "EPYC" DDR5`
- `"R7625" OR "R7615" "2x" "DDR5" -laptop -desktop`

---

## Memory Configuration Rules (CRITICAL)

**SP5 12-Channel Architecture Requires:**
- **1 DIMM per channel minimum** for full bandwidth (12 DIMMs/socket)
- **Balanced population:** 6 DIMMs per CPU (1 per channel) or 12 DIMMs per CPU (2 per channel)
- **Speed impact:** 1 DPC (DIMM per channel) = DDR5-4800; 2 DPC = DDR5-4400
- **Capacity tiers:** 16GB, 32GB, 64GB, 128GB, 256GB (3DS) RDIMM

**Recommended Minimum for Inference Node:**
- 2-socket: 512GB (8x 64GB RDIMM @ 1 DPC = DDR5-4800) — **4 DIMMs per socket**
- 1-socket: 256GB (4x 64GB RDIMM @ 1 DPC = DDR5-4800)
- **Do not run 2 DPC unless capacity >512GB/socket needed** — bandwidth penalty

**DDR5 RDIMM Pricing (July 2026):**
- 64GB RDIMM (single): ~$180-220
- 8x 64GB kit: ~$1,400-1,800
- 16x 64GB kit (2-socket full 1DPC): ~$2,800-3,600

---

## Procurement Decision Matrix

| Factor | R7625 (2S) | R7615 (1S) | DL385 Gen11 (2S) |
|--------|------------|------------|------------------|
| **Core Density** | ⭐⭐⭐⭐⭐ (192-256C) | ⭐⭐⭐ (96-128C) | ⭐⭐⭐⭐⭐ (192-256C) |
| **GPU Attach (PCIe Gen5 x16)** | ⭐⭐⭐⭐⭐ (6 slots) | ⭐⭐⭐ (3 slots) | ⭐⭐⭐⭐ (4-8 slots) |
| **Memory Bandwidth** | ⭐⭐⭐⭐⭐ (24ch) | ⭐⭐⭐ (12ch) | ⭐⭐⭐⭐⭐ (24ch) |
| **Storage Density** | ⭐⭐⭐⭐ (24 bay) | ⭐⭐⭐ (8-12 bay) | ⭐⭐⭐⭐⭐ (36 bay) |
| **Price/Performance** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| **Vendor Support** | Dell/xByte | Dell/xByte | HPE/3rd party |
| **Rack Density** | 2U = 1 node | 2U = 1 node | 2U = 1 node |

**Decision: R7625 Primary, DL385 Gen11 Secondary**

---

## Budget & Timeline (Task 2 Output)

**Target Budget:** $18,000-25,000 per 2-socket node  
**Quantity:** 1 node (replace K11-Alpha) + 1 node (supplement) = 2 nodes max initially  
**Total CapEx:** $36,000-50,000  

**Timeline:**
| Phase | Duration | Activities |
|-------|----------|------------|
| Sourcing | 30 days | xByte quotes, eBay saved searches, DealsDesk outreach |
| Procurement | 30 days | PO, payment, shipping, receiving inspection |
| Deployment | 30 days | Rack/stack, power (240V 30A), networking, OS, GPU install, validation |
| Cutover | 7 days | Migrate 780M inference from K11-Alpha, validate, decommission DDR3 node |

**Target K11-Alpha Cutover:** Q4 2026 (October)

---

## K11-Alpha Migration Context

**Current K11-Alpha (Retire/Repurpose):**
- Xeon E5-2650 v2 (2x 8C/16T, DDR3, PCIe 3.0)
- 192GB DDR3, 4x RTX 3060 12GB
- **Cannot upgrade to DDR4/DDR5** — socket LGA2011, DDR3 only
- **Post-migration role:** 4x 3060 GPU inference head (llama.cpp), DDR3 CPU runs OS + model orchestration only

**Workload Migration (per k11-alpha-inference-dedication.md):**
| Workload | From | To |
|----------|------|-----|
| 780M Inference | K11-Alpha | R7625 (GPU) |
| Training (Gemma 4 12B) | K11-Alpha | EVO-X2 (128GB) |
| Scrapers | K11-Alpha | KVM slices ($1-3/mo) |
| DB (people_unified) | K11-Alpha | R740XD (DDR4) |
| A2A Hub | Node Zero | R7625 or VPS |

---

## Database Tracking Requirements (Gap Analysis)

**Tables to Create in `altair` schema:**
```sql
-- Hardware price history with form factor tracking
CREATE TABLE altair.hardware_price_history (
    id BIGSERIAL PRIMARY KEY,
    component_type TEXT, -- 'server', 'cpu', 'ram', 'gpu', 'storage'
    vendor TEXT,
    model TEXT,
    specifications JSONB,
    form_factor TEXT, -- 'RDIMM', 'UDIMM', 'SODIMM', 'LPDDR5X'
    socket TEXT, -- 'SP5', 'LGA4677', 'AM5', etc.
    price_usd NUMERIC(10,2),
    condition TEXT, -- 'new', 'refurbished', 'used'
    sale_price BOOLEAN DEFAULT false,
    source_url TEXT,
    recorded_at TIMESTAMPTZ DEFAULT now()
);

-- Hardware targets for procurement planning
CREATE TABLE altair.hardware_targets (
    id BIGSERIAL PRIMARY KEY,
    category TEXT, -- 'server', 'cpu', 'ram', 'gpu', 'storage'
    make TEXT,
    model TEXT,
    specifications JSONB,
    target_role TEXT, -- 'inference', 'training', 'db', 'scraper', 'orchestrator'
    priority INTEGER, -- 1=critical, 2=high, 3=nice-to-have
    budget_min_usd NUMERIC(10,2),
    budget_max_usd NUMERIC(10,2),
    status TEXT DEFAULT 'researching', -- researching, shortlisted, approved, purchased, deployed
    notes TEXT,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);
```

**Action:** Run migration before next procurement cycle. Populate with xByte R7625 config as first entry.

---

## Quick Reference: Deliberation Output Template

```json
{
  "position": "RECOMMEND Dell PowerEdge R7625 (2x EPYC 9554, 512GB DDR5-4800, 8x 3.84TB NVMe) as primary inference node. HPE DL385 Gen11 as fallback. Budget $18-25K/unit. Timeline: 90 days to cutover.",
  "confidence": "85%",
  "bottleneck": "No eBay sold listings for R7625/DL385 Gen11 — xByte quote is only firm price. Need DealsDesk to source 2-3 comparable used listings.",
  "evidence": "EPYC 9004 12-ch DDR5-4800 > Xeon 8-ch for memory-bound inference. R7625 6x PCIe Gen5 x16 supports 4-6 GPU attach. xByte EPYC 9554 at $2,999 is 45% off list. R740XD precedent at $780-1000 for 40C DDR4 — DDR5 premium justified by 3x bandwidth and PCIe Gen5.",
  "recommendation": "1. DealsDesk: Source 3x R7625 used listings in 14 days. 2. Request xByte formal quote for 2x 9554 / 512GB / 8x NVMe config. 3. Provision 240V 30A circuit in rack. 4. Order 4x RTX 6000 Ada / A100 80GB for GPU attach. 5. Target K11-Alpha inference migration by Oct 15, 2026."
}
```