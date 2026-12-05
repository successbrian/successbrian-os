# Procurement Analysis — July 2026

## Overview

Full hardware procurement analysis with market data, pricing comparisons, and decision frameworks. Updated July 27, 2026.

## Key Findings

### EVO-X1 Pricing (Verified)
- 128GB/2TB configuration: $1,699 total ($1,399 barebones after subtracting RAM and NVMe)
- 64GB/1TB configuration: $1,399 total
- Radeon 8060S with 96GB UMA VRAM

### DDR5 SODIMM Pricing Surge (Jul 2026)
- 64GB DDR5 SODIMM kit: ~$520-535 (was ~$90-110 previously)
- 128GB DDR5 (2x64GB): ~$1,040-1,070
- AI/HBM demand has driven DDR5 prices up 5-6x

### GMKtec K12
- Barebone price: $359.99
- Supports up to 128GB DDR5 (2x64GB SODIMM)
- Radeon 780M, OCuLink, dual 2.5GbE
- Triple M.2 PCIe 4.0 slots

### FIREBAT MN56
- Barebone price: ~$275
- Supports up to 96GB DDR5 (2x48GB SODIMM)
- Radeon 780M, OCuLink, dual 2.5GbE
- Zen 4 CPU (Ryzen 8745HS)

### Barebone Cost Calculation
When evaluating a system with included components, subtract used market value of those components from total price.

Example: 780M with 32GB DDR5 + 1TB NVMe for $300
- Used 32GB DDR5: ~$50-60
- Used 1TB NVMe: ~$35-45
- Barebones cost: $300 - $50-60 - $35-45 = $195-205

## Decision Framework

### EVO-X1 vs SODIMM Slot Machines
| Factor | EVO-X1 128GB/2TB | 2x K12 | MN56 |
|--------|-------------------|--------|------|
| Barebones Cost | ~$1,399 | ~$730-770 | ~$455-495 |
| ML Throughput | GPU-accelerated | CPU batch | CPU batch |
| RAM | 128GB unified | 128GB each | 96GB |
| Scalability | Fixed | Add more later | Single machine |
| Cost-Effectiveness | 4.8/10 | 7.0/10 | 5.8/10 |

### Buying Criteria
- 780M barebone under $275
- 760M barebone under $150
- Must have OCuLink, dual 2.5GbE
- 96GB RAM minimum, 128GB preferred
- Subtract included component values from total price

## Daily Tracking
- GMKtec K12 barebone pricing
- 64GB/128GB DDR5 SODIMM pricing
- FIREBAT MN56 pricing
- eBay/Amazon/Newegg deals at target prices
- Price history tracking
- Best buying window identification

## Sources
- Gemini deep research (Jul 27, 2026)
- eBay sold listings
- Amazon/Newegg current pricing
- Minipcdeal sites