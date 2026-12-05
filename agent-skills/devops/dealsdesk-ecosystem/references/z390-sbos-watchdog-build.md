# Z390 SBOS/Lyra Watchdog Build — i3-8350K + 128GB

## Context

Brian has a 26x mixed CPU lot from iGreen Electronics (PA recycler, $54 total).
The gem: **i3-8350K** (Coffee Lake, 4C/4T @ 4.0GHz, unlocked, UHD 630 iGPU).
This chip was NOT in the listing title — classic recycler pattern.

Goal: Build a 1U or 2U rack node for SBOS watcher + Lyra pipeline monitor.
No GPU needed (UHD 630 integrated). 128GB RAM for CPU inference headroom.

## Chipset Trap

The i3-8350K is **LGA1151 v2** (Coffee Lake, 300-series chipset).
It does NOT work in LGA1151 v1 boards (100/200-series, Skylake/Kaby Lake).
A Precision 3620 (C236, LGA1151 v1) is physically compatible but electrically INCOMPATIBLE.

**Required:** Z370 or Z390 chipset (300-series).

## Build Spec

| Component | Requirement | Why |
|-----------|------------|-----|
| **CPU** | i3-8350K | Already owned (from 26-CPU lot) |
| **Board** | Z390 ATX, 4x DDR4 DIMM, HDMI/DP | 128GB needs 4x32GB; iGPU output required |
| **RAM** | 4x 32GB DDR4 UDIMM, DDR4-2666+ | Dual-channel controller, 128GB total |
| **Chassis** | 2U short-depth | 4 DIMM slots = ATX board = 2U minimum |
| **Cooler** | Low-profile 2U (≤68mm) | 91W TDP, no OC planned |
| **PSU** | 300-400W 80+ | No GPU draw, minimal load |
| **Storage** | 256GB NVMe | SBOS daemon + logs, tiny footprint |

## Pricing (Aug 2026, PicClick eBay Aggregator)

### Z390 ATX Boards
| Tier | Price | Models |
|------|:-----:|--------|
| Budget | $70 | Gigabyte Z390 Aorus PRO, ASRock Z390 Phantom Gaming 4S |
| Sweet spot | $75-85 | MSI Z390-A PRO, ASUS PRIME Z390-A, Gigabyte Z390 UD |
| Premium | $100-130 | ASUS ROG STRIX Z390-E, Gigabyte AORUS PRO WIFI |

### 32GB DDR4 UDIMM (per stick, need 4)
| Brand | Price/stick |
|-------|:----------:|
| Kingston KVR32N22D8/32 | $140 |
| Corsair Vengeance LPX 32GB | $140 |
| Samsung M378A4G43BB2 | $150 |
| Crucial CT32G4DFD832A | $150 |

**Total: $630 (budget) to $810 (premium), realistic ~$680**

Note: 32GB UDIMM sticks are relatively rare on used market.
Most "32GB" eBay listings are 2x16GB kits — verify before buying.

## CPU Inference Capability

128GB on dual-channel Coffee Lake means:
- Can load ~100GB models (70B-120B at Q4-Q6 quantization)
- Throughput: ~2-4 tok/s for 70B+, ~5-8 tok/s for 30B range
- Good for: overnight batch inference, SBOS daemons, Lyra monitoring
- Not for: real-time chat, interactive inference

The 4C/4T is the bottleneck, not the RAM. For SBOS/Lyra workloads
(python daemons, systemd checks, pipeline monitoring), 4 cores is plenty.

## Prior Art

- `cpu-lot-recovery-math.md` — the 26-CPU lot this chip came from
- `cpu-lot-hunting-recycler-pattern.md` — recycler gem detection pattern
- `board-lifecycle-management.md` — what happens when this node is eventually swapped out
