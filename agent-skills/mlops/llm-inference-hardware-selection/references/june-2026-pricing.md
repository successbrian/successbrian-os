# June 2026 Hardware Pricing (Verified)

## Confirmed Systems for Qwen LLM

### MeLE Overclock4C N300 32GB/512GB
- Price: $639.99 (Amazon)
- Specs: Intel N300, 32GB DDR4, 512GB SSD, USB-C PD power
- Status: IN STOCK
- Link: B0DHV9PYGJ

### MINIX NEO Z300-0dB 16GB/512GB  
- Price: $499.90 (Amazon)
- Specs: Intel N300, 16GB DDR4 (upgradeable to 32GB), 512GB SSD
- Status: IN STOCK
- Link: B0DDKZW186

### MINISFORUM UM790 Pro (Radeon 780M)
- Price: $769 (full) / $384.98 barebone (no RAM/SSD)
- Specs: Ryzen 9 7940HS, 780M (unified memory), DDR5, USB4
- Note: Can use all system RAM for LLM via ROCm unified memory
- Link: eBay search for "um790+pro"

### GIGABYTE B550M + Ryzen 3800X + 32GB Bundle
- Price: $149 (eBay computercurt)
- Specs: ATX motherboard, 3800X, 32GB DDR4-3000
- Note: Needs case + PSU for complete build
- Link: eBay 376962712742

## RAM Pricing (June 2026)
- DDR4 32GB SODIMM: $120-180
- DDR5 32GB SODIMM: $340-390 (AI datacenter demand)
- Crucial/Kingston 256GB NVMe SSD: $25-35

## eBay Search Patterns
```bash
# Find N300 systems
site:ebay.com Intel+N300+32GB+RAM

# Find 780M systems  
site:ebay.com Radeon+780M+32GB

# Find barebones
site:ebay.com barebone+N300+OR+barebone+780M
```

## Key Decision Factors
1. **780M unified memory**: All system RAM usable (not just VRAM)
2. **LPDDR5 soldered**: Cannot upgrade (avoid for Qwen 3.6)
3. **USB-C PD power**: Simplifies deployment for client sites
4. **N300 vs N97**: N300 has 8 cores, N97 has 4 cores