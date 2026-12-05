# LGA 2011 (X79) DDR3 ECC Multi-GPU Procurement Analysis

## Context
4 LGA 2011 motherboards incoming. Each needs 64GB DDR3 ECC (4x16GB RDIMM). Dual or triple GPU per system. URGENT priority.

## RAM Sourcing

### 16GB DDR3 ECC RDIMM
- **Target:** 16x 16GB DDR3 ECC RDIMM (4 boards × 4 DIMMs)
- **Used market price:** $20–$35 each
- **Total estimated cost:** ~$800–$1,400
- **Primary source:** eBay server surplus listings
- **Secondary sources:** Core 4 Solutions (Eden Prairie MN), Twin Cities ITADs, server liquidation auctions
- **QVL compatibility:** Must verify with X79 motherboard model before purchase

### 32GB DDR3 ECC RDIMM (Alternative)
- **Target:** 4x 32GB DDR3 ECC RDIMM (4 boards × 2 DIMMs)
- **Used market price:** $40–$60 each
- **Total estimated cost:** ~$160–$240
- **Note:** Limited supply, higher per-GB cost but fewer modules to source

### LRDIMM Option
- 16GB DDR3 ECC LRDIMM at $25–$40 each
- Low-profile form factor, fits more DIMMs per board
- Verify X79 board LRDIMM support before purchasing

## 4U Chassis Recommendations

### Primary: OCG4660-4H12-C
- **Price:** ~$350–$450
- **GPU support:** 4x dual-slot GPUs, max 335mm length
- **Fans:** 3x 12038 hot-swappable
- **PSU:** User-provided (1200W+ recommended for triple GPU)
- **Best for:** Purpose-built GPU server, highest density

### Alternative: Supermicro SC846
- **Price:** ~$400–$500
- **GPU support:** Dual GPU optimized
- **PSU:** 1200W/1000W redundant (included or user-provided)
- **Fans:** Multiple 120mm
- **Best for:** Enterprise-grade reliability, hot-swap PSU

### Budget: Chenbro RM42300
- **Price:** ~$282
- **GPU support:** ATX, 7 expansion slots
- **Fans:** 3x 120mm
- **PSU:** Rear mount, user-provided
- **Best for:** Compact industrial, dust-proof filter

## PSU Requirements

### Dual GPU (e.g., 2x RTX 3060)
- **Min PSU:** 600W
- **Recommended:** 750W 80+ Bronze
- **Total GPU draw:** ~300W

### Dual GPU (e.g., 2x RTX 4070)
- **Min PSU:** 850W
- **Recommended:** 1000W 80+ Gold
- **Total GPU draw:** ~450W

### Triple GPU (any)
- **Min PSU:** 1000W
- **Recommended:** 1200W 80+ Titanium
- **Total GPU draw:** ~600-900W

### Triple GPU + CPU
- **Min PSU:** 1200W
- **Recommended:** 1500W 80+ Titanium
- **Total draw:** ~750-1050W (add 150W for CPU + overhead)

## Fan Configuration

| Configuration | Fans | Airflow Pattern | Best For |
|--------------|------|-----------------|----------|
| Standard | 3x 120mm | Front-to-back | Dual GPU, low wattage |
| Enhanced | 6x 120mm | Front-to-back | Dual GPU, high wattage |
| Maximum | 8-12x 120mm | Push-pull | Triple GPU, sustained loads |

## Pitfalls

1. **GPU Length Clearance:** OCG4660-4H12-C supports up to 335mm. Always verify GPU length against chassis spec before purchasing.
2. **Proprietary PSU Mounts:** Rackmount cases often use proprietary PSU mounts. Standard ATX PSU may need a mounting adapter.
3. **DDR3 ECC vs Non-ECC:** LGA 2011 X79 boards REQUIRE DDR3 ECC. Non-ECC DDR3 will not POST on most X79 boards.
4. **32GB UDIMMs Blocked:** Xeon E3-1200 v2/v3 IMC only supports 8Gb die density. 32GB UDIMMs will NOT POST. Maximum RAM per board is 64GB (4x16GB).
5. **DDR3 ECC RDIMM Scarcity:** Supply is shrinking as data centers migrate to DDR4/DDR5. Source immediately.

## Total Build Cost Estimate (4 Systems)

| Component | Cost Range | Notes |
|-----------|-----------|-------|
| 4x LGA 2011 Motherboards | TBD by Brian | Incoming, not yet procured |
| 16x 16GB DDR3 ECC RDIMM | $800–$1,400 | Used market |
| 4x Chassis (OCG4660-4H12-C) | $1,400–$1,800 | ~$350-450 each |
| 4x PSU (1200W 80+ Titanium) | $1,200–$2,000 | ~$300-500 each |
| 4x Dual GPU (RTX 3060 or equivalent) | $1,200–$2,400 | ~$300-600 each |
| 4x Fans (6x 120mm) | $400–$800 | ~$100-200 each |
| **Total** | **$5,000–$8,400** | 4 complete systems |

## Verification Commands

```bash
# Check eBay sold comps for DDR3 ECC RDIMM pricing
# Search: "16GB DDR3 ECC RDIMM" on eBay, filter by sold items

# Check Core 4 Solutions availability
# Contact: info@core4solutions.com, (952) 548-5713

# Verify GPU length in chassis spec
# Check OCG4660-4H12-C spec sheet for max GPU length (335mm)

# Verify PSU compatibility with chassis
# Check PSU mount type (standard ATX vs proprietary)
```