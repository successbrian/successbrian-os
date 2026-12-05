# Hardware Targets Reference — July 2026

Complete hardware tracking database. Prices from `altair.hardware_price_history`. 
NEVER guess prices — only reference verified purchases or current market research.

## Priority 1 — BUY NOW

| Model | Type | Price | Notes |
|-------|------|-------|-------|
| EVO-X2 128GB | Strix Halo | $1,499 | Training king. 128GB unified, 256 GB/s, 40 CU. Cheaper than F5A+64GB DDR5. |
| ACEMAGIC F5A | Strix Point | $639 barebones | Socketed DDR5 to 128GB. OCuLink. 890M 16 CU. |
| Crucial 48GB DDR5 | RAM | $550 kit | Memflation. No relief until 2028. |

## Priority 2 — INFERENCE FLEET

| Model | Type | Price | Notes |
|-------|------|-------|-------|
| M6 Ultra 32GB | 760M | $399 ready | Best value inference node. 128GB capable. Harvest RAM for F5A. |
| M6 Ultra barebones | 760M | $259 | Add your own RAM. |
| MOREFINE M900 | Strix Point | $539 barebones | 860M 8 CU. OCuLink. Dual LAN. Budget Strix Point. |
| K11 barebones | 780M | $469 | Current Alpha/Bravo base. Capped at 96GB. |

## Priority 3 — GPU

| Model | VRAM | Price | Notes |
|-------|------|-------|-------|
| RTX 3060 12GB | 12GB | $225 used | Best GPU under $300. Stack 2x = 24GB poor man's 3090. |
| RTX 3090 24GB | 24GB | $700 used | Can train. Tensor Cores. Dream GPU. |
| RX 6800 16GB | 16GB | $280 used | ROCm-stable. Best AMD value. |

## Priority 4 — SCRAPER/DB TIER (DDR4)

| Model | RAM | Price | Notes |
|-------|-----|-------|-------|
| Optiplex 7060 Micro | 64GB max | $150 used | Tiny, 35W, perfect scraper. |
| EliteDesk 800 G4 | 64GB max | $130 used | Solid HP scraper. |
| ThinkCentre M920q | 64GB max | $140 used | Lenovo tiny. |

## Priority 5 — KILLED / SKIP

| Model | Why Killed |
|-------|-----------|
| R720 | DDR3 chokes multi-instance LLM. $10-14/mo power. Space heater. |
| R710 | Same as R720 but older. |
| Tesla P40 | No Tensor Cores, no Flash Attention, no FP16. Slow. |
| Tesla M40 | Lacks modern compute. |
| GTX 1080 Ti | 11GB too small for modern agents. |
| Used DDR5 | Scam risk. Silent data corruption. |

## REPLACEMENT: R730

| Model | Price | Notes |
|-------|-------|-------|
| R730 barebones | $300-400 | DDR4, better C-states, worth premium over R720. |
| 128GB DDR4 ECC | $100-150 | 4x 32GB RDIMM. Much cheaper than DDR5. |

## DDR5 Price Reality (July 2026)

| Kit | Price | Source |
|-----|-------|--------|
| 96GB (2x48GB) | $699 | Brian's actual purchase |
| 48GB kit | $500-600 | Market avg |
| 32GB kit | $320-480 | Market avg |
| 64GB kit | $820-1,300 | Market avg |

Memflation: AI consuming >60% of DRAM supply. 30-50% quarterly increases. No relief until 2028.
