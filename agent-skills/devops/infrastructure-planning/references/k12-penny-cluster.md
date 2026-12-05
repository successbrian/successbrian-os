# K12 Hardware Specs & Penny Cluster Configuration (Updated Jul 26, 2026)

## K12 Hardware Specs (GMKtec K12)

| Spec | Value |
|------|-------|
| CPU | Ryzen 7 255 or Ryzen 7 8745HS (slightly slower than K11's 8845HS) |
| GPU | Radeon 780M (12 CUs, 16GB dedicated VRAM) |
| RAM | 64GB DDR5-5600 sweet spot; 96GB max (2x48GB DDR5-5600) |
| Network | 2× 2.5GbE |
| Ports | Oculink, USB4 |
| Price | $311-$389 barebone (cheapest 780M option) |
| Max UMA VRAM | 16-32GB (780M caps at 16-32GB shared) |

## Penny Instance Configuration — K12 (Updated)

Each K12 can run 1-2 penny instances simultaneously:

| Instance | VRAM Needed | RAM Needed | Notes |
|----------|-------------|------------|-------|
| Penny #1 | ~9GB (Q6) | ~4GB (Ollama) | Base workhorse |
| Penny #2 | ~9GB (Q6) | ~4GB (Ollama) | Second instance via UMA |
| **Total** | **~18GB** | **~8GB** | Well within 64GB RAM + 16-32GB VRAM |

**Note:** The 780M's UMA frame buffer caps at 16-32GB regardless of total system RAM. K12's 64GB RAM provides plenty of system memory but only 16-32GB is available as shared VRAM for the 780M.

## Cluster Scaling — K12

| Nodes | Instances/Node | Total Instances | Aggregate Throughput |
|-------|----------------|-----------------|---------------------|
| 5 K12s | 2 | 10 | ~300 t/s |
| 10 K12s | 2 | 20 | ~600 t/s |

## K12 vs K11 Comparison

| Feature | K11 | K12 |
|---------|-----|-----|
| CPU | Ryzen 7 8845HS (8C/16T) | Ryzen 7 255/8745HS (slightly slower) |
| GPU | Radeon 780M (12 CUs) | Radeon 780M (12 CUs) |
| RAM | 64GB DDR5 (upgradable) | 64GB DDR5 (upgradable) |
| Max UMA VRAM | 16-32GB | 16-32GB |
| Penny Instances | 1-2 | 1-2 |
| Price | $479 barebone | $311-$389 barebone |
| Network | 2× 2.5GbE + WiFi 6E | 2× 2.5GbE |
| Oculink | Yes | Yes |
| USB4 | Yes | Yes |

## Key Insight

K12 is the cheapest entry point for penny inference nodes at $311-$389 barebone. However, K11 offers a faster CPU (8845HS vs 255/8745HS) and WiFi 6E. Both have identical GPU capabilities (780M, 12 CUs, 16-32GB UMA VRAM).

## EVO-X1 as Alternative

At $1,149.99, the EVO-X1 (Strix Point, 890M, 64GB max UMA VRAM) is now cheaper than building a K11 with 64GB DDR5 RAM (~$1,234-$1,684). The 890M's 64GB UMA VRAM ceiling supports 2-3 penny instances vs the 780M's 1-2 instances. However, the EVO-X1 has soldered RAM (not upgradable).