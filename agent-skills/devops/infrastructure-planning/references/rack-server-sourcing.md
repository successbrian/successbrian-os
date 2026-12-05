# Rack Server Sourcing Patterns for Xeon E5 Fleet

## Successful eBay Patterns (2026)

### Dell R720XD (2U, dual-socket)
- **Price range:** $150-250 (complete chassis)
- **Features:** 24x drive bays, redundant PSUs, iDRAC
- **Max RAM:** 256GB DDR3 ECC
- **Best for:** High-density compute, storage expansion

### HP DL380e Gen8 (1U, dual-socket)
- **Price range:** $120-200 (complete chassis)
- **Features:** 1U form factor, iLO, good cooling
- **Max RAM:** 256GB DDR3 ECC
- **Best for:** Power efficiency, rack density

### Supermicro 2U Twin-Node
- **Price range:** $200-300
- **Features:** 2x dual-socket in 2U, shared PSUs
- **Max RAM:** 128GB per node
- **Best for:** Cost efficiency, 4 CPUs in 2U

## Sourcing Strategy

1. **Search terms:** "Dell R720XD", "HP DL380e Gen8", "Xeon E5 dual socket"
2. **Look for complete chassis** (motherboard + PSU + backplane)
3. **Check RAM compatibility** (must support 256GB DDR3 ECC)
4. **Verify drive bay count** (need room for cache drives)

## Component Matching

Once chassis is sourced:
- **RAM:** 8x 32GB ECC DDR3 (dealsdesk has pricing pipeline)
- **Boot drive:** Use existing 128GB M.2 SATA II SSDs
- **Cache drive:** 1TB SATA HDD per system

## Power Requirements

**Per dual-socket system:** ~400-500W under load
**4 systems:** ~2,000-2,200W total
**120V setup:** Need 2x 20A circuits (3,000W capacity)