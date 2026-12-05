# Node Echo Build-Out — Hardware Details & Pricing

## Node Identity
- **Graph Node ID:** 64 ("Node Echo Build-Out")
- **Kind:** operation
- **Status:** active
- **Linked Goal:** 1498 ("Complete Node Echo build (X11SSL-F, E3-1230V6, 64GB ECC)")
- **Initiative:** 15

## Parts Status

### In Hand ✅
| Component | Spec | Notes |
|-----------|------|-------|
| Motherboard | Supermicro X11SSL-F | C236 chipset, LGA1151 |
| CPU | Xeon E3-1230V6 | 4C/8T, 3.5/3.9GHz, 8MB cache |
| NVMe SSD | 128GB | Boot drive |

### Need to Procure 🔴
| Component | Spec | Est. Cost | Blocker ID | Notes |
|-----------|------|-----------|------------|-------|
| **RAM** | 4x16GB DDR4-2666 ECC UDIMM | $125 | 7 | X11SSL-F requires UNBUFFERED ECC (UDIMM). "E" in PC4-21300E = unbuffered. RDIMM will NOT boot. |
| **Chassis** | Supermicro SC842TQ-665B 4U | $150 | 8 | 665W redundant PSU, 8x 3.5" hot-swap bays |

## Motherboard Specs (X11SSL-F)

| Spec | Detail |
|------|--------|
| Chipset | Intel C236 |
| Socket | LGA1151 |
| RAM | 4x DDR4 ECC UDIMM, up to 64GB (4x16GB), 2666/2400/2133 MHz |
| **Onboard LAN** | **Dual 1GbE — Intel i210-AT** |
| Expansion | 1x PCIe 3.0 x8 (in x16), 1x PCIe 3.0 x8, 1x PCIe 3.0 x4 (in x8) |
| Storage | 6x SATA3 (6Gbps) via C236, RAID 0/1/5/10 |
| IPMI | Integrated IPMI 2.0 + KVM |
| Form Factor | Micro-ATX (9.6" x 9.6") |

## Networking Gap & Solution

| Current | Need | Solution |
|---------|------|----------|
| 2x 1GbE (onboard i210-AT) | 4+ ports for cluster interconnect | **4x 4-port 1GbE NICs ($100)** — Blocker #13 |
| | | One NIC per node: Node Echo, ProDesk #1, ProDesk #3, WordPress node |

## eBay Search Strings for RAM (Critical)

**Must include:** UDIMM, ECC, unbuffered
**Must exclude:** RDIMM, SODIMM, Registered, Laptop

```
16GB DDR4 2666 ECC UDIMM -RDIMM -SODIMM -Registered -Laptop
PC4-21300E 16GB ECC UDIMM -RDIMM -SODIMM -Registered
DDR4 2666 ECC Unbuffered 16GB -RDIMM -SODIMM -Registered -Laptop
```

**Key:** "E" in PC4-21300E = ECC Unbuffered (UDIMM) ✅
**Avoid:** "R" = Registered (RDIMM) ❌

## Pricing (Sept 2026)

| Component | Market Range | Budget |
|-----------|--------------|--------|
| 4x16GB DDR4-2666 ECC UDIMM (2x 32GB kits) | $80-150 used | $125 |
| SC842TQ-665B chassis | ~$150 used | $150 |
| **Node Echo subtotal** | | **$275** |

## Financial Blockers
| ID | Item | Cost | Funded | Priority |
|----|------|------|--------|----------|
| 7 | Node Echo RAM | $125 | No | high |
| 8 | Node Echo Chassis | $150 | No | high |
| 14 | Precision 3620 A2000 12GB GPU | TBD | No | high |

## Timeline Target
- **RAM + Chassis procurement:** Independent of car/move funding
- **Build completion:** Target before Console Room 2027 (Jan 22-24, 2027)
- **Deployment:** Node Echo takes Altair + ecosystem services from K11-Alpha