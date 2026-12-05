# 11U HPC Pod — Procurement BOM v1.1

**Classification:** Hardware Procurement — v1.3 Architecture (MS-02 Ultra Internal GPU)
**Date:** 2026-09-18
**Version:** 1.1

---

## BOAT HEADER

| Field | Value |
|-------|-------|
| **Project** | 11U HPC Pod Phase 1 Build |
| **Architecture** | v1.3 (MS-02 Ultra Internal GPU + 7 MACO + 7 GPU docks) |
| **Ship Sequence** | See Priority Order below |
| **Vendor Consolidation** | Amazon (primary), Amphenol/Mouser (cables), Digi-Key (fans), MikroTik (switch), CDW (PDU) |

---

## ZONE 1 + ZONE 3: GPU DOCKS (×4 each = 8 total → 7 for MACO)

| Qty | Item | Part # | Vendor | Unit Price | Line Total |
|-----|------|--------|--------|------------|------------|
| 7 | External GPU Dock (PCIe 4.0 x4 OCuLink, SFF-8611) | Sonnet Echo Express III-D (or equivalent) | Amazon / B&H | $500 | $3,500 |
| 7 | ATX Power Supply per dock (300-450W) | Generic ATX (or dock-included) | Amazon | $80 | $560 |
| 7 | **OCuLink flexible twinax cable (0.5m, Gen4 x4, SFF-8611)** | **Amphenol 10141823-0001LF** | **Amphenol / Mouser** | **$120** | **$840** |
| 7 | GPU — RTX 4090 24GB option | EVGA RTX 4090 FTW3 / PNY RTX 4090 | Amazon / Newegg | $1,600 | $11,200 |
| | **Zone 1+3 Subtotal (RTX 4090 config)** | | | | **$16,100** |
| 7 | GPU — RTX 6000 Ada 48GB option | PNY RTX 6000 Ada / EVGA RTX 6000 Ada | Amazon / Newegg | $4,500 | $31,500 |
| | **Zone 1+3 Subtotal (RTX 6000 Ada config)** | | | | **$41,900** |

---

## ZONE 2: COMPUTE BLOCK

### Storage Host — 1× MINISFORUM MS-02 Ultra (Internal GPU)

| Qty | Item | Part # | Vendor | Unit Price | Line Total |
|-----|------|--------|--------|------------|------------|
| 1 | **MINISFORUM MS-02 Ultra Barebone** (Core Ultra 5 235HX, no storage/OS) | **MS-02 Ultra** | **Minisforum / Amazon** | **$594** | **$594** |
| 4 | **64GB DDR5-5600 SO-DIMM** (256GB total) | **Kingston Fury Impact / Crucial** | **Amazon / Newegg** | **~$200 ea** | **~$800** |
| 1 | Internal PCIe 4.0 NVMe 4TB (OS + PostgreSQL) | Samsung 990 Pro 4TB / WD SN850X 4TB | Amazon | $350 | $350 |
| 1 | 8-bay DAS enclosure (USB4 V2) | OWC ThunderBay 8 | Amazon / B&H | $800 | $800 |
| 1 | **Hardware RAID controller (PCIe 4.0 x8 HBA)** | **Broadcom MegaRAID 9560-24i** | **Amazon / Newegg** | **$350** | **$350** |
| | **MS-02 Ultra Subtotal** | | | | **~$2,894** |

### Worker Farm — 7× AOOSTAR MACO

| Qty | Item | Part # | Vendor | Unit Price | Line Total |
|-----|------|--------|--------|------------|------------|
| 7 | AOOSTAR MACO (Ryzen 7 6850H, 24GB LPDDR5) | MACO (standard SKU) | Amazon / AliExpress | $600 | $4,200 |
| 21 | NVMe 2TB PCIe 4.0 (3 per MACO) | Samsung 980 Pro 2TB / WD SN770 2TB | Amazon | $120 | $2,520 |
| | **MACO Farm Subtotal** | | | | **$6,720** |

### Thermal Management

| Qty | Item | Part # | Vendor | Unit Price | Line Total |
|-----|------|--------|--------|------------|------------|
| 3 | **Delta AFB1212GHE-CF00 (120mm, 240 CFM, 1.05 inH2O)** | **AFB1212GHE-CF00** | **Digi-Key / Mouser** | **$55** | **$165** |
| 4 | Blanking baffles (1U steel plates) | Custom / ServerRacks.com | Amazon / ServerRacks | $75 | $300 |
| | **Thermal Subtotal** | | | | **$465** |

### Network + Cabling

| Qty | Item | Part # | Vendor | Unit Price | Line Total |
|-----|------|--------|--------|------------|------------|
| 1 | 24-port 2.5GbE managed switch (VLAN capable) | MikroTik CRS326-24G-2S+RM | Amazon / MikroTik | $400 | $400 |
| 16 | Cat6a patch cables (0.5-1m, shielded) | Generic Cat6a shielded | Amazon | $10 | $160 |
| | **Network Subtotal** | | | | **$560** |

---

## GPU FOR MS-02 ULTRA (INTERNAL)

| Qty | Item | Part # | Vendor | Unit Price | Line Total |
|-----|------|--------|--------|------------|------------|
| 1 | RTX 4000 SFF Ada 20GB (dual-slot low-profile) | PNY VCNRTX4000ADALP-PB | Amazon / Newegg | $1,100 | $1,100 |
| | **MS-02 Ultra GPU Subtotal** | | | | **$1,100** |

---

## POWER DISTRIBUTION

| Qty | Item | Part # | Vendor | Unit Price | Line Total |
|-----|------|--------|--------|------------|------------|
| 1 | **APC AP7900B (1U, 12-outlet switched, SNMPv3)** | **AP7900B** | **Amazon / CDW** | **$550** | **$550** |
| 1 | Mean Well DC power distribution (N+1 redundancy) | Mean Well RSP-1500-48 × 2 | Amazon / Newegg | $250 | $500 |
| 8 | UPS for ATX PSUs (optional, recommended) | APC BE600M | Amazon | $60 | $480 |
| | **Power Subtotal** | | | | **$1,530** |

---

## MANAGEMENT & MONITORING (Software — Free)

| Item | License | Notes |
|------|---------|-------|
| Prometheus + Grafana + Loki | Apache 2.0 | Open source, runs on MS-02 Ultra |
| Promtail (log aggregation) | Apache 2.0 | Deploys on all 8 nodes |
| snmp_exporter (APC PDU) | Apache 2.0 | Runs on MS-02 Ultra |
| Tailscale (control plane) | Free tier | 100 devices, sufficient |
| Ansible | GPL-3.0 | Open source, runs from Altair/K11-Alpha |
| n8n | Sustainable Use | Already deployed on Node Zero |

| Qty | Item | Part # | Vendor | Unit Price | Line Total |
|-----|------|--------|--------|------------|------------|
| 1 | APC AP7900B rack mount kit | APC RK7900 | Amazon | $30 | $30 |
| | **Monitoring Subtotal** | | | | **$30** |

---

## TOTAL ESTIMATES

| Component | RTX 4090 Config | RTX 6000 Ada Config |
|-----------|-----------------|---------------------|
| GPU Docks + PSUs + Cables | $4,900 | $4,900 |
| GPUs (MACO: 7× RTX 4090 + MS-02 Ultra: RTX 4000 SFF Ada) | $12,300 | $32,600 |
| MS-02 Ultra + Storage | $2,894 | $2,894 |
| MACO Farm (7 nodes + NVMe) | $6,720 | $6,720 |
| Thermal + Baffles + Switch + Cables | $1,025 | $1,025 |
| Power Distribution | $1,530 | $1,530 |
| Monitoring Mount | $30 | $30 |
| **TOTAL** | **~$29,500** | **~$49,700** |

---

## PRIORITY ORDER (Ship in This Sequence)

| Wave | Items | Why |
|------|-------|-----|
| **Week 1** | MS-02 Ultra + 4× 64GB DDR5 + HBA + DAS enclosure + internal NVMe | Storage foundation — everything depends on it |
| **Week 1** | 24-port switch + 16× Cat6a cables | Network backbone |
| **Week 2** | 7× MACO + 21× NVMe | Worker nodes |
| **Week 2** | APC PDU + Mean Well PSU modules | Power infrastructure |
| **Week 3** | 7× GPU docks + 7× ATX PSUs + 7× Amphenol twinax | GPU infrastructure |
| **Week 3** | 7× GPUs (MACO) + 1× GPU (MS-02 Ultra internal) | Highest loss/theft risk — **last to arrive** |
| **Week 4** | Delta fans + blanking baffles + rack assembly | Thermal before power-on |
| **Week 4** | Burn-in test + Phase 4 validation | Don't put workloads on until validated |

---

## VENDOR SUMMARY

| Vendor | Items | Notes |
|--------|-------|-------|
| **Amazon** | MS-02 Ultra, MACO, NVMe, GPUs, dock PSUs, Cat6a, HBA, DAS, UPS, PDU kit | Primary vendor |
| **Amphenol / Mouser** | 7× 10141823-0001LF twinax cables | **CRITICAL** — order early, lead time 5-10 days |
| **Digi-Key / Mouser** | 3× Delta AFB1212GHE-CF00 fans | In stock, fast shipping |
| **MikroTik** | CRS326-24G-2S+RM switch | Amazon or MikroTik direct |
| **CDW / Amazon** | APC AP7900B PDU | Confirm SNMPv3 support |
| **Minisforum** | MS-02 Ultra direct | Warranty priority — consider direct from minisforum.com |
| **ServerRacks** | Blanking baffles | Custom 1U/2U steel plates |
| **Broadcom / Newegg** | MegaRAID 9560-24i | Verify PCIe 4.0 x8 mechanical fit in MS-02 Ultra slot |

---

## BUDGET NOTES

1. **GPU budget is 40-60% of total cost.** If budget constrained: start with RTX 4000 SFF Ada ($1,100 each) instead of RTX 4090 ($1,600). Saves $4,000, still 24GB VRAM.
2. **MACO is best value** at ~$600 for 8C/16T + 24GB LPDDR5 + 3× NVMe + 2× 2.5GbE. No comparable node at this price.
3. **MS-02 Ultra is the critical node** — single point of failure for PG + storage + orchestration. Run on UPS + consider warm standby on K11-Alpha.
4. **Amphenol cables are the bottleneck** — 5-10 day lead time from Amphenol/Mouser. Order Week 1 alongside MS-02 Ultra.
5. **DDR5 64GB SO-DIMM pricing** — $812 is inflated third-party. Target ~$200-250/stick at MSRP. Order from Crucial/Kingston direct if possible.
6. **11U rack** — not in BOM (assumes existing rack). If new: 11U open-frame rack ~$150-250.

---

## PROCUREMENT CHECKLIST

- [ ] **Week 1:** Order MS-02 Ultra (Minisforum direct or Amazon) — confirm Core Ultra 5 235HX SKU
- [ ] **Week 1:** Order 4× 64GB DDR5-5600 SO-DIMM (Kingston/Crucial — confirm 64GB per slot in BIOS)
- [ ] **Week 1:** Order Amphenol 10141823-0001LF ×7 (lead time check — order extra 1 spare)
- [ ] **Week 1:** Order Broadcom MegaRAID 9560-24i — verify PCIe 4.0 x8 mechanical fit
- [ ] **Week 1:** Order MikroTik CRS326-24G-2S+RM
- [ ] **Week 2:** Order 7× MACO (verify 24GB LPDDR5-6400, 3× NVMe slots in spec)
- [ ] **Week 2:** Order APC AP7900B (verify SNMPv3 support)
- [ ] **Week 3:** Order 7× GPU docks + ATX PSUs
- [ ] **Week 3:** Order 7× GPUs (RTX 4090 or RTX 6000 Ada) + 1× RTX 4000 SFF Ada — **last shipment**
- [ ] **Week 4:** Order Delta AFB1212GHE-CF00 fans + blanking baffles (if not arrived earlier)
- [ ] **All orders:** Verify all SKUs against this BOM before checkout — one wrong spec = 15-min re-image or rack modification