# Standard Form Factor Dual-Socket Boards (X99 / Purley) — Non-Proprietary

## User Requirement
**Hard requirement: NO "for parts or not working" listings.** Only standard SSI-EEB / E-ATX boards that fit standard server cases. No blade, no OEM proprietary (Dell/HP/HPE custom), no Chinese budget brands (Machinist, Huananzhi) for production.

---

## Current eBay Listings (Sep 2026) — Clean, Non-Parts

| Board | Form Factor | Socket | Gen | Price | Condition | Link |
|-------|-------------|--------|-----|-------|-----------|------|
| **Supermicro X10DRG-HT** | SSI-EEB (12"×13") | Dual LGA2011-3 | Broadwell-EP/Haswell-EP (v3/v4) | **$55** | Open box | [eBay](https://www.ebay.com/itm/358144619564) |
| **Tyan S7076** | SSI-EEB | Dual LGA2011-3 | v3/v4 | **$100‑$110** | Used | [eBay](https://www.ebay.com/itm/167582868725) |
| **Supermicro X11DDW-NT** | SSI-EEB (Wide I/O) | Dual LGA3647 | Skylake-SP / Cascade Lake-SP | **$91‑$135** | Used | [eBay](https://www.ebay.com/itm/800162378062) |

---

## Search/Filter Technique (to exclude parts/accessories)

```python
def filter_clean_boards(results):
    """Return only actual motherboard listings, no parts/accessories."""
    filtered = []
    for r in results:
        title_lower = r['title'].lower()
        cond = r.get('condition', '').lower()
        
        # Skip accessories
        if any(bad in title_lower for bad in [
            'shield', 'io ', 'backplate', 'bios chip', 'cable', 
            'connector', 'foam', 'bracket', 'manual', 'memory', 
            'ram', 'kit with', '+'
        ]):
            continue
        
        # Skip parts listings
        if 'parts' in title_lower or 'for parts' in title_lower:
            continue
        if cond in ['for parts or not working']:
            continue
        
        # Must mention board keywords
        if any(kw in title_lower for kw in ['motherboard', 'mainboard', 'server board']):
            filtered.append(r)
    return filtered
```

---

## Board Details

### Supermicro X10DRG-HT — **Best Value for Quality/Standard**
- **Form factor:** SSI-EEB (12" × 13") — fits any standard SSI-EEB case
- **Socket:** Dual LGA2011-3 (R3/R4)
- **CPU support:** E5-2600 v3 (Haswell-EP) / v4 (Broadwell-EP)
- **Memory:** DDR4 RDIMM/LRDIMM, 16 slots (8 per CPU), up to 1TB
- **IPMI:** Yes (dedicated BMC)
- **PCIe:** 40 lanes per CPU (PCIe 3.0)
- **Power:** 8+4 pin (or 8+8) CPU power
- **Price seen:** $55 open box

### Tyan S7076 — Solid Alternative
- **Form factor:** SSI-EEB
- **Socket:** Dual LGA2011-3
- **CPU support:** E5-2600 v3/v4
- **Memory:** DDR4 RDIMM, 16 slots
- **IPMI:** Yes
- **Price seen:** $100‑$110 used

### Supermicro X11DDW-NT — Next-Gen (Purley)
- **Form factor:** SSI-EEB Wide I/O (12" × 13.68")
- **Socket:** Dual LGA3647 (Purley)
- **CPU support:** Skylake-SP / Cascade Lake-SP (8100/8200/6200 series)
- **Memory:** 6-channel DDR4 per CPU, 24 slots total, up to 3TB
- **IPMI:** Yes
- **PCIe:** 48 lanes per CPU (PCIe 3.0)
- **UPI:** 2-3 links between CPUs
- **AVX-512:** Yes
- **Price seen:** $91‑$135 used
- **Note:** **Not compatible with E5 v3/v4** — requires new Purley CPUs

---

## Boards to Avoid (Proprietary / Non-Standard)

| Board | Issue |
|-------|-------|
| Intel S2600KP | Blade form factor — requires Intel blade chassis |
| Dell Quanta X898568-001 | OEM proprietary — custom front panel, PSU, mounting |
| HPE ProLiant DL380 Gen10 board | OEM proprietary — custom mounting, fan headers |
| Supermicro X10DRT-PIBF | Node pull from 1U/2U — may lack IPMI, non-standard I/O |
| ASRock EP2C602 | No clean non-parts listings currently |
| Any "for parts" listing | Hard requirement: NO |

---

## Procurement Checklist

Before buying any board from this list:

1. [ ] Verify **revision** (ask seller for BIOS version / PCB rev)
2. [ ] Confirm **IPMI/BMC functional** (ask for screenshot or test report)
3. [ ] Check **CPU power connectors** (8+4 or 8+8 for 140W CPUs)
4. [ ] Confirm **I/O shield included** (or source standard SSI-EEB shield)
5. [ ] Verify **no bent pins** (request close-up photos of socket)
6. [ ] Check **seller history** (>99% positive, 5+ server items sold)

---

## Compatible CPUs (for X10DRG / Tyan S7076)

| CPU | Cores/Threads | Base/Turbo | TDP | Typical Used Price (ea) |
|-----|---------------|------------|-----|------------------------|
| E5-2680 v4 | 14/28 | 2.4/3.3 | 120W | $15-25 |
| E5-2690 v4 | 14/28 | 2.6/3.5 | 135W | $20-35 |
| E5-2696 v4 | 22/44 | 2.2/3.7 | 150W | $40-60 |
| E5-2699 v4 | 22/44 | 2.2/3.6 | 145W | $50-80 |

---

## Memory (DDR4 RDIMM)

| Config | Price (used, per module) | Notes |
|--------|--------------------------|-------|
| 16GB DDR4-2400 RDIMM | $15-25 | 8Gb die |
| 32GB DDR4-2400 RDIMM | $35-55 | 8Gb die, dual-rank |
| 64GB DDR4-2400 LRDIMM | $80-120 | 3DS, quad-rank |

**Target per board:** 64-128GB (4-8×16GB or 2-4×32GB per CPU)

---

## Chassis Compatibility

Standard SSI-EEB (12" × 13") fits:
- Supermicro SC846 (24-bay, 2U)
- Supermicro SC836 (16-bay, 2U)
- Chenbro RM42300 (4U)
- OCG4660-4H12-C (4U, multi-GPU)
- Any standard 2U/4U server chassis with SSI-EEB mounting

---

## Decision Matrix

| Priority | Board | Why |
|----------|-------|-----|
| 1 | **Supermicro X10DRG-HT ($55)** | Standard SSI-EEB, IPMI, DDR4, cheapest clean listing, known-good Supermicro quality |
| 2 | **Tyan S7076 (~$100)** | Also SSI-EEB, IPMI, DDR4, solid vendor, less common = fewer BIOS updates |
| 3 | **Supermicro X11DDW-NT ($91-135)** | Purley platform (Skylake-SP), 6-ch DDR4, AVX-512, UPI — **requires new CPUs** |

---

## Related Skills
- `infrastructure-planning` — parent umbrella (this reference file)
- `rack-server-sourcing.md` — older DDR3 patterns (R720XD, DL380e Gen8)
- `dealsdesk-listing-monitor` — eBay monitoring patterns (filtering, rate limits)
- `staging-validation-pipeline` — staging→validation→promotion for scrapers