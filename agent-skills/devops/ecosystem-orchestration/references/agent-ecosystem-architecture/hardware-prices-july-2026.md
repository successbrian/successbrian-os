# Hardware Price Reference — July 2026 (from 19 rounds of Gemini research)

## DDR5 SODIMM (memflation — no relief until 2028)
- AI consuming >60% of DRAM supply. Prices increasing 30-50% quarterly.
- 96GB kit (2x48GB): $699 (Brian's Bravo purchase — verified)
- 32GB stick: ~$350 (estimate, needs verification)
- 48GB stick: ~$350 (estimate, needs verification)
- DDR4 is 3x cheaper per GB. Only buy DDR5 for NPU-assisted inference.

## DDR4 ECC
- 32GB RDIMM: $50-60 (eBay, sweet spot)
- 128GB total: ~$200
- DDR4 servers recommended: R730 ($200-250 barebones)

## DDR3 ECC
- 32GB RDIMM: $30-40 (sweet spot — dirt cheap)
- 16GB RDIMM: $12-15
- Only for FLIPPING, not for 24/7 ecosystem use (power tax eats savings)

## Mini PCs (STRONG BUY)
- GMKtec K11 barebones: $469 (verified purchase)
- GMKtec M6 Ultra 32GB: $399 (ready-to-go inference node)
- GMKtec M6 Ultra barebones: $259
- ACEMAGIC F5A barebones: $639 (sale code ACEFANF5A, regular $769)
- MOREFINE M900 barebones: $539 (budget Strix Point, Oculink, socketed DDR5)
- EVO-X2 128GB: $1,499 (training king, Strix Halo, 256 GB/s)

## Servers
- Dell R730 barebones: $200-250 (DDR4, iDRAC, recommended for DB)
- Dell R730xd: $350-400 (12 drive bays)
- R720: SKIP for 24/7 — DDR3 chokes LLMs, $170/yr idle power

## GPUs
- RTX 3060 12GB: ~$225 used (BEST GPU UNDER $300, CUDA, 360 GB/s)
- RTX 3090 24GB: ~$700 used (can train, Tensor Cores)
- Tesla P40 24GB: SKIP — Pascal, no Tensor Cores, no Flash Attention
- 2x RTX 3060 = $400 = 24GB effective "poor man's 3090"

## Storage
- NVMe Gen4 1TB: $90-110 (worth it for PostgreSQL WAL)
- NVMe Gen3 1TB: $60-70
- Intel DC S3710 800GB-1.6TB: $40-70 used (legendary endurance)

## Power Costs (annual at $0.12/kWh, 24/7)
- E5-2680 v2 (DDR3): ~$170/yr
- E5-2680 v4 (DDR4): ~$120/yr
- M6 Ultra (Ryzen): ~$25/yr

## Build Ladder
- $200 → TinyMiniMicro (Qwen worker)
- $500 → R730 + 128GB DDR4 + NVMe Gen4 (DB workhorse)
- $700 → RTX 3090 24GB (training GPU)
- $1,000 → 1x R730 + 3x Mini PCs (Golden Homelab)
- $1,500 → EVO-X2 128GB (training king)

## Power/Infrastructure
- 1500VA line-interactive UPS: $200-350 (20-30 min at 400W)
- Fanless 2.5GbE: QNAP QSW-1108 or TP-Link TL-SG108-M2
- 410W fleet = 25% of 15A circuit. Room for 3x growth.
- Heat: 1,400 BTU/hr. Manageable with ventilation.
