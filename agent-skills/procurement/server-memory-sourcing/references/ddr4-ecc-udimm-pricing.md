# DDR4 ECC UDIMM Pricing Research (Sept 2026)

## Node Echo RAM: 4x16GB DDR4-2666 ECC UDIMM

**Motherboard:** Supermicro X11SSL-F (C236 chipset)
**CPU:** Xeon E3-1230V6
**Requirement:** 4x DDR4 ECC UDIMM (unbuffered), 2666/2400MHz, 16GB each = 64GB total

## eBay Search Terms (Critical Precision)

**Must include:** UDIMM, ECC, unbuffered
**Must exclude:** RDIMM, SODIMM, Registered, Laptop, "ECC Reg"

### Working Search Strings
```
16GB DDR4 2666 ECC UDIMM -RDIMM -SODIMM -Registered -Laptop
PC4-21300E 16GB ECC UDIMM -RDIMM -SODIMM -Registered
DDR4 2666 ECC Unbuffered 16GB -RDIMM -SODIMM -Registered -Laptop
```

## Current Market Pricing (Sept 2026)

| Source | Configuration | Price Range | Notes |
|--------|---------------|-------------|-------|
| **Used OEM pulls (SK Hynix, Micron, Samsung)** | 16GB stick | **$45-75** | Best value. Pulled from Dell/HP/Lenovo workstations. |
| **Used 32GB kit (2x16GB)** | 2x16GB | **$80-150** | Best path: buy 2 kits = 4x16GB = $160-300 |
| **New "compatible" (A-Tech, NEMIX)** | 16GB stick | $130-190 | Avoid. No reason to pay retail for DDR4 ECC. |
| **DealsDesk comps** | 32GB (2x16GB) UDIMM | $30-60 used | "E" in PC4-21300E = ECC Unbuffered |

## Key Identifier: The "E" Designation
- **PC4-21300E** = ECC **Unbuffered** (UDIMM) ✅
- **PC4-21300R** = ECC **Registered** (RDIMM) ❌ — will NOT boot in X11SSL-F / Precision 3620
- RDIMMs are $15-25 but useless for this build

## Budget for Financial Blocker
- **4x16GB (2x 32GB kits): $125 midpoint** ($80-150 range)
- **Decoupled from car/move** — independently fundable via single DealsDesk flip

## X11SSL-F Compatibility Notes
- C236 chipset supports DDR4 ECC UDIMM up to 64GB (4x16GB)
- 2666MHz native, downclocks to 2400MHz with E3-1230V6
- 4 DIMM slots, unbuffered only — NO RDIMM, NO LRDIMM

## Related Financial Blockers
- Blocker #7: Node Echo RAM — 4x16GB DDR4-2666 ECC UDIMM ($125, high priority, goal 1498)
- Blocker #8: Node Echo Chassis — SC842TQ-665B ($150, high priority, goal 1498)
- Blocker #14: Precision 3620 A2000 12GB GPU (TBD, high priority, goal 1498)