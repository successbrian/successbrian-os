# Hardware Research — July 5-26, 2026
> 103+ findings across 14+ Gemini research rounds. All prices verified or flagged.

## 2026 Pricing Reality (Critical Correction)
DDR5 and NVMe pricing has been radically disrupted in 2026 by memory and NAND supply constraints. All cost estimates must be verified against current retail prices before use.

| Component | Old Estimate | 2026 Reality | Source |
|-----------|-------------|-------------|--------|
| 64GB DDR5 SODIMM (2×32GB) | $140-$300 | **$700-$1,150** | Gemini retail audit Jul 26 |
| 1TB NVMe Gen4 SSD | $55 | **$90-$135** | Gemini retail audit Jul 26 |
| 2TB NVMe Gen4 SSD | $55 | **$190-$349** | Gemini retail audit Jul 26 |
| EVO-X1 (32GB/1TB) | $1,499 | **$1,149.99** | GMKtec official store |
| EVO-X1 (64GB/1TB) | N/A | **$1,399.99** | GMKtec official store |
| EVO-X2 (128GB/1TB) | $1,499 | **$3,499.99** | GMKtec official store |
| K11 fully built (64GB) | ~$620 | **~$1,234-$1,684** | K11 barebone $479 + RAM $700-$1,150 + NVMe $90-$135 |

**Rules:**
- Never use historical pricing for 2026 hardware cost estimates
- Always verify DDR5 SODIMM and NVMe prices before building cost models
- EVO-X1 at $1,149.99 (32GB/1TB) is now cheaper than building a K11 with 64GB RAM (~$1,234-$1,684)
- EVO-X2 at $3,499.99 is the correct price — the $1,499 figure was from an incorrect earlier source
- EVO-X1 has soldered RAM (32GB or 64GB max, not upgradable) and 2x M.2 slots (up to 8TB total storage)
- EVO-X2 has 128GB LPDDR5X (soldered), Radeon 8060S (40 CUs), 96GB max UMA VRAM
- K11/K12 with 780M: 64GB RAM is the sweet spot; 96GB is overkill (780M can only use ~32GB shared VRAM)

## DDR5 Reality
No relief until 2028. AI consuming >60% of DRAM supply.
30-50% quarterly price increases projected.
Brian's actual purchase: 96GB DDR5 (2x48GB) = $699
Current: 32GB kit $320-480, 48GB kit $500-600, 64GB kit $820-1,300
128GB DDR4 ($200) is 3x cheaper than 64GB DDR5 ($700)
Only buy DDR5 for NPU-assisted inference. DDR4 for everything else.
DO NOT buy used DDR5 — scam city. DO NOT harvest from laptops — mostly soldered LPDDR5.

## Mini PC Tier
| Machine | Price | RAM | iGPU | Max RAM | Notes |
|---------|-------|-----|------|---------|-------|
| EVO-X2 128GB | $3,499.99 | 128GB LPDDR5X | 8060S (40 CU) | 128GB | Strix Halo. Training king. 256 GB/s. 96GB UMA VRAM. |
| EVO-X1 32GB/1TB | $1,149.99 | 32GB LPDDR5X (soldered) | 890M (16 CU) | 64GB | Strix Point. 1TB NVMe standard. 2x M.2 slots (8TB max). |
| EVO-X1 64GB/1TB | $1,399.99 | 64GB LPDDR5X (soldered) | 890M (16 CU) | 64GB | Strix Point. 1TB NVMe standard. 2x M.2 slots (8TB max). |
| F5A barebones | $639 | socketed | 890M (16 CU) | 128GB | Strix Point. Oculink. |
| M900 barebones | $539 | socketed | 860M (8 CU) | 96GB | Budget Strix Point. Oculink. |
| K11 barebones | $469 | socketed | 780M (12 CU) | 96GB | Phoenix. Brian owns 2. Fully built ~$1,234-$1,684 with 2026 RAM pricing. |
| M6 Ultra 32GB | $399 | 32GB DDR5 | 760M (8 CU) | 128GB | Inference node. Donor RAM. |

## Server Tier (for our ecosystem, NOT for flipping)
| Machine | Price | RAM Type | Notes |
|---------|-------|----------|-------|
| R730 | ~$350 barebones | DDR4 ECC | Better idle power. DDR4 bandwidth. Minimum for DB server. |
| R730xd | ~$500 barebones | DDR4 ECC | 12 drive bays. Worth it if >4 drives. |
| R720 | ~$150 | DDR3 | SKIP for 24/7. DDR3 chokes LLMs. $170/yr idle power. Flip only. |

## GPU Tier
| GPU | Price | VRAM | Notes |
|-----|-------|------|-------|
| RTX 3060 12GB | ~$225 used | 12GB | Best GPU under $300. Can stack 2x for 24GB. |
| RTX 3090 24GB | ~$700 used | 24GB | Can train. Dream GPU. |
| Tesla P40 | ~$175 used | 24GB | SKIP. No Tensor Cores. No Flash Attention. Pascal is dead. |

## RAM Prices (July 2026)
| Type | Capacity | Price |
|------|----------|-------|
| DDR3 ECC | 32GB RDIMM | $30-40 |
| DDR3 ECC | 16GB RDIMM | $12-15 |
| DDR4 ECC | 32GB RDIMM | $50-60 |
| DDR5 SODIMM | 48GB | $280-350 |
| DDR5 SODIMM | 32GB | $350-400 |

## Power Costs
| Architecture | Idle | Load | Annual ($0.12/kWh) |
|-------------|------|------|--------------------|
| E5-2680 v2 (DDR3) | 110W | 300W | $170 |
| E5-2680 v4 (DDR4) | 70W | 250W | $120 |
| M6 Ultra (Ryzen) | 10W | 45W | $25 |

## Build Path (funded by flips)
$200 → TinyMiniMicro (Qwen worker)
$500 → R730 + 128GB DDR4 + NVMe Gen4 (DB server)
$1,000 → 1x R730 + 3x Mini PCs (GOLDEN HOMELAB)
$1,500 → EVO-X2 128GB (training)

## Key Research Finding
DDR3 servers should be used while we have them — for learning Proxmox, LXC, NATS, replication. Every lesson transfers to better hardware. Replace only when DDR4 replacement is proven stable for 7+ days.