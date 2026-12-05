# EVO-X1 Verified Specs & Pricing (Strix Point)

## Hardware Specifications

| Spec | Value |
|------|-------|
| APU | Ryzen AI 9 HX 370 (Strix Point, Zen 4) |
| iGPU | Radeon 890M (16 CUs, 128-bit bus) |
| Max UMA VRAM | 64GB (BIOS-configurable) |
| RAM | 32GB or 64GB LPDDR5X (soldered, NOT upgradable) |
| Standard Storage | 1TB PCIe 4.0 NVMe M.2 2280 |
| M.2 Slots | 2x M.2 2280 PCIe 4.0 NVMe (up to 4TB each, 8TB total) |
| NPU | 80 TOPS |
| Network | Dual 2.5GbE |
| Expansion | Oculink port for eGPU |
| USB | USB4 |

## Pricing (July 2026)

| Configuration | Price | Source |
|---------------|-------|--------|
| 32GB RAM + 1TB NVMe | $1,149.99 | GMKtec official, Amazon |
| 64GB RAM + 1TB NVMe | $1,399.99 | GMKtec official |

## Availability

- **In stock** — GMKtec official storefront, Amazon, Micro Center, Walmart
- No widespread backorder delays or discontinuation notices
- Third-party marketplaces (Newegg, AliExpress) show price variance ($1,099-$1,525)

## Key Notes

- RAM is soldered — cannot upgrade beyond 64GB
- 1TB NVMe standard, 2x M.2 slots for expansion to 8TB total
- Only supports NVMe PCIe protocol — no SATA SSD support
- 890M has 128-bit bus (vs 8060S's 256-bit bus) — lower VRAM ceiling
- At $1,149.99, EVO-X1 is now cheaper than building a K11 with 64GB DDR5 RAM (~$1,234-$1,684)

## Penny Inference Capacity

Each penny instance needs ~9GB VRAM at Q6 quantization. The 890M with 64GB UMA VRAM supports 2-3 concurrent penny instances.