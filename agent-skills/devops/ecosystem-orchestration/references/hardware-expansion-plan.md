# Hardware Expansion Plan — Funded by DealsDesk Flips

## Pricing Rule

**NEVER guess hardware prices.** All real prices live in `altair.hardware_prices`. Web search snippets lie — scalper listings, outdated pages, wrong regions. Brian's actual purchases are the only truth.

```sql
SELECT make, model, spec, price, verified FROM altair.hardware_prices ORDER BY category;
```

## Current Inventory

| Machine | RAM | Role | Status |
|---------|-----|------|--------|
| K11-Alpha | 96GB DDR5 | Production: agent hub, primary DB, gateway | Active |
| K11-Bravo | 96GB DDR5 | Training: GPT-OSS 20B QLoRA | Arrived Jul 4 |
| EPYC 7001P | 128GB DDR4 | Training: GLM 4.7 Flash QLoRA | Arriving mid-July |

## Verified Prices (Brian's Purchases)

| Component | Price | Date |
|-----------|-------|------|
| GMKtec K11 barebones (Ryzen 9 8945HS) | $469 | Jun 2026 |
| 96GB DDR5-5600 SODIMM (2x48GB Crucial) | $699 | Jun 2026 |
| 1TB NVMe SSD | $65 | Jun 2026 |
| **K11-Class All-In (96GB)** | **$1,233** | |

## Target Nodes

### Inference Tier: GMKtec M6 Ultra — $384 all-in (Estimated)

| Component | Cost | Status |
|-----------|------|--------|
| Barebones (Ryzen 5 7640HS, 760M 8CU) | $259 | ⚠️ retail, unverified |
| 32GB DDR5-5600 SODIMM (2x16GB) | ~$85 | ⚠️ estimated from 96GB price |
| 512GB NVMe SSD | ~$40 | ⚠️ estimated |
| **Total** | **~$384** | |

Runs GLM 4.7 Flash Q8 (~25GB) OR GPT-OSS 20B Q8 (~22GB). RAM is socketed (upgradeable to 128GB).
6C/12T Zen 4, Radeon 760M RDNA 3. Estimated 8-12 t/s.

### Strix Point Alternative: ACEMAGIC F5A — $639 barebones

| Component | Cost | Status |
|-----------|------|--------|
| Barebones (Ryzen AI 9 HX 370, 890M 16CU) | $639 | Pre-order w/ code ACEFANF5A |
| 64GB DDR5-5600 SODIMM (2x32GB) | ~$466 | Estimated proportional from $699/96GB |
| 1TB NVMe SSD | ~$65 | Estimated |
| **Total (64GB)** | **~$1,170** | |

12C/24T Zen 5 + 4x Zen 5c, RDNA 3.5 890M (16 CUs). Socketed DDR5 up to 128GB. OCuLink, Dual USB4, Dual 2.5G LAN, Wi-Fi 7. Better CPU/iGPU than K11.

**F5A vs K11 tradeoff:**

| | F5A (Strix Point) | K11 (Hawk Point) |
|---|---|---|
| Architecture | Zen 5 + RDNA 3.5 | Zen 4 + RDNA 3 |
| iGPU | 890M (16 CU) | 780M (12 CU) |
| Max RAM | 128GB socketed | 96GB socketed |
| Barebones | $639 | $469 |
| With 64GB | ~$1,105 | ~$935 |
| With 96GB | ~$1,338 | $1,168 |

### Training Tier: GMKtec EVO-X2 — $1,499

| Spec | Value |
|------|-------|
| CPU | Ryzen AI Max+ 395 (16C/32T Zen 5, 5.1GHz) |
| iGPU | Radeon 8060S (40 CUs RDNA 3.5) |
| RAM | 128GB LPDDR5X-8000 unified (soldered) |
| Bandwidth | ~256 GB/s (3x socketed DDR5) |
| LLM perf | 30-65 t/s on 70B models |
| Price | $1,499 (128GB/2TB, Micro Center) |

Unified memory with 3x bandwidth of socketed DDR5. Trains both GLM 4.7 Flash and GPT-OSS 20B simultaneously with full QLoRA headroom.

### Budget Tier: Qwen 2.5 7B on Repurposed Hardware

Any machine with 8GB+ RAM. DDR3, DDR4 — doesn't matter. Model loads in 5GB, responds in <500ms. Old DDR3 server with 128GB → Proxmox → 10 VMs → 10 Qwen workers at 20 classifications/sec.

Use cases: deal triage, seller response classification, listing quality filter, price reasonability, scam detection.

## Funding Path

Brian flips cheap servers ($30-75 buy, $200-500 sell, ~$100-400 profit each).

| Target | Cost | Flips Needed |
|--------|------|-------------|
| 1x GMKtec M6 Ultra (inference) | ~$384 | 3-4 |
| 1x Dell Optiplex Micro (scraper/DB) | ~$150 | 2 |
| 1x EVO-X2 (training) | $1,499 | 13-15 |

## Why 760M over 780M for Inference

LLM token generation is memory-bandwidth-bound, not compute-bound. Both iGPUs share the same DDR5 controller. The 780M's extra 4 CUs idle waiting for RAM. 40% more cost for 5-10% more speed.

## Why EVO-X2 over K11 for Training

The EVO-X2's unified memory has 256 GB/s vs 89 GB/s for socketed DDR5. For training, bandwidth = speed. The K11's only advantage is socketed (upgradeable) RAM.
