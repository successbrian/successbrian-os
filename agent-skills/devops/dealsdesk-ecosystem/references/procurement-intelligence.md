# Procurement Intelligence — CPU Lots, GPUs, Surplus Recovery

## CPU Lot Hunting Pattern (Proven Jul 31, 2026)

**The buy:** 26 CPUs for $54 ($2.08/chip) from iGreen Electronics (grview), Douglassville PA. Three gems (8350K $35, 9100 $25, 8100 $20) hidden among 23 older chips.

**The pattern:**
- Recyclers list by count, not value. They don't know or care about K-series chips.
- Title lists the common/cheap models. Real gems are only in the description list.
- Free shipping on bulk CPU lots = recycler moving volume at thin margin.

**Search terms (eBay saved searches):**
```
"lot of processors" cpu
"mixed cpu lot" "processor lot"
"lot of intel" cpu -xeon
"processor lot" i3 i5 i7
```

**Negative keywords to filter out:** -scrap -gold -recovery -"for parts" -untested -broken -"as is"

**Valuation tiers:**
- INSTANT BUY: i7-6700+, i5-8400+, i3-8100+, any Ryzen, Xeon E3 v5/v6. Worth $25+ each.
- GOOD VALUE: i3-6100/7100, Pentium G4560, i5-2400 through 4590. Worth $10-20 each, DDR4.
- DECENT: Haswell i3s (4130-4170), Ivy Bridge i3s (3220-3240). Worth $5-15, DDR3 but usable.
- NOT WORTH: Core 2, Pentium 4, LGA 775, AMD FX, engineering samples.

**Price thresholds:**
- BUY IMMEDIATELY: lot price < total value of 2 best chips
- BUY IF GOOD: $3-5/chip average, 5+ Haswell or newer
- PASS: > $10/chip, untested lots, scrap lots, seller < 97% feedback

**Surplus recovery:** Sell unneeded chips individually at $8-12 each. The iGreen lot math: $54 in → $100-162 projected → $54-108 profit + 9 free keepers.

## The 48GB GPU Cliff

No 40GB+ cards exist under $2,000. The market has a hard wall at 32GB:
- $125-200: 24-32GB (M40, P40, MI50)
- $2,000+: 40GB+ (A100, A40, L40)

The MI50 at $180/32GB HBM2 is the best capacity-per-dollar until A100 decommissioning (~2027-2028).

## MI50 vs M40

| | M40 | MI50 |
|---|---|---|
| VRAM | 24GB GDDR5 | 32GB HBM2 |
| Bandwidth | 288 GB/s | 1,024 GB/s |
| Architecture | Maxwell 2015, 28nm | Vega 20 2018, 7nm |
| FP16 | ❌ None | ✅ 26.8 TFLOPS |
| Price | $125 | $180 |
| $/GB bandwidth | $0.43 | $0.18 |

MI50 has 3.6x the bandwidth for 1.4x the price. For LLM inference (bandwidth-bound), ~3.5x faster token generation.

## iGPU Value (UHD 630, HD 530, HD 4400)

| iGPU | In Chips | Enables |
|------|---------|---------|
| UHD 630 | 8350K, 9100, 8100 | Waydroid (Android automation), QuickSync video, GPU Playwright |
| HD 530 | i3-6100 | Headless Playwright, basic video |
| HD 4400 | i3-4130 through 4170 | Light Playwright only, no Android support |

Waydroid REQUIRES Vulkan. UHD 630 has Vulkan 1.1. HD 4400 does not. The 9100 can run 2 Android instances for Instagram/TikTok automation. This is new ecosystem capability without a phone farm.

## Phase Priority (CPU-First)

1. CPU/RAM nodes ($200-400) — used office PCs with 32-64GB DDR4. Offload infrastructure models from K11.
2. First GPU ($180-350) — one MI50 or RTX 3060. Unlocks Morpheus + Code + Vision.
3. GPU fleet ($1,000-2,500) — 6x MI50 Rome. Only after Phase 1+2 prove models deliver revenue.

Not GPU-first. K11-Alpha already runs 9 of 10 models today.
