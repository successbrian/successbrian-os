# K12, DDR5, FIREBAT Pricing — Aug 14, 2026 (daily analysis)

Live-captured via browser (firebatpc.com, gmktec.com, amazon.com). web_search/web_extract still useless for pricing (SearXNG backend). eBay BIN medians pulled from `price_history` (ddr5_nvme_price_sweep.py, 08:42 run).

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M)

| Config | Price | Source | Notes |
|--------|-------|--------|-------|
| Base (min RAM/SSD) | $379.99 (reg $559.99) | gmktec.com | "⚡Price increase coming soon" banner — 3rd day live |
| 16GB DDR5 / 1TB (8745HS upgrade) | $639.99 (list $949.99) | Amazon | "Save 5% on 2 select items" = only pair deal |
| 32GB DDR5 / 512GB | $749.99 (list $799.99) | Amazon | — |
| Barebone | **DOES NOT EXIST** | — | confirmed again Aug 14 |

**Value finding:** GMKtec K8 Plus (8845HS) @ $489.99 is the cheapest 8845HS-class machine — $390 cheaper than FIREBAT MN56 8745HS ($876.82) for the same CPU class. K11 (8945HS) @ $509.99.

## DDR5 SODIMM

| Product | Price | Source |
|---------|-------|--------|
| **Timetec 64GB (2×32GB) 5600** | **$678.99** | Amazon — 🆕 NEW LOW (first sub-$700) |
| TEAMGROUP Elite 64GB (2×32GB) | $729.99 | Amazon (Overall Pick) |
| Crucial CT2K32G56C46S5 | $799.99 | Amazon |
| G.SKILL Ripjaws 64GB CL40 | $1,049.99 | Amazon |
| 2×32GB kit (eBay BIN median) | $889.41 | eBay Browse API |
| 2×48GB kit (eBay BIN median) | $1,514.54 | eBay Browse API |

**Critical:** Single 64GB stick does NOT exist → no 2×64GB (128GB) kit exists. Ceiling = 2×48GB (96GB) @ ~$1,515. Brian's $150-200 target is 3.4× below market; reset to $600-680.

## FIREBAT (firebatpc.com)

| Model | CPU | Price | Status |
|-------|-----|-------|--------|
| MN56 | 8745HS | $876.82 | Regular, no sale |
| MN56 | H 255 | $827.81 | Regular, no sale |
| AM02 | 8745HS | $507.64 (reg $607.64) | Sale — but lacks OCuLink/USB4 |
| AM02 | H 255 | $542.09 (reg $742.90) | Sale |
| A8 | H 255 | $1,000.00 | Regular |

No MN56 barebone. No $550 MN56.

## Scenario Math (Aug 14)

**Wave 1 — 2× K12 @ $1,100/pair ($550 ea)**
- GMKtec official base: 2 × $379.99 = **$759.98** → $340 UNDER budget ✅
- Amazon 16GB/1TB: 2 × $639.99 = $1,279.98, less 5% "save on 2" = **$1,215.98** → $116 over ❌
- Verdict: pair achievable only via official base config, not Amazon.

**Wave 2 — 2× K12 @ $250/machine ($500)**
- INFEASIBLE. No barebone SKU at any price. Floor = $379.99.

**FIREBAT MN56 @ $550** — INFEASIBLE ($827.81–$876.82). Only FIREBAT value play is AM02 @ $507.64 but fails spec (no OCuLink/USB4).

**Combined 6-machine**
- 4× K12 base + 2× K8 Plus = **$2,499.94**
- 4× K12 base + 2× AM02 8745HS = $2,535.24
- + 64GB RAM ×6 (Timetec) = +$4,073.94

## Buying Windows

- **K12 base @ $379.99** is the actionable buy this cycle — price-increase banner = now-or-later window. Lock before increase.
- **64GB SODIMM floor cracked** $729.99 → $678.99 (Timetec). WATCH → BUY if it dips toward $600.
- **FIREBAT MN56** flat at $827/$876 since Aug 13. Skip — K8 Plus beats it on value.
- Amazon "save 5% on 2" is not a real pair discount vs the $760 official-base pair.

## Recommendations (for Brian)

1. Kill procurement targets: "$250 K12 barebone" and "$550 FIREBAT MN56" — barebones don't exist for either; they'll never fill.
2. Buy GMKtec K12 base @ $379.99 (hits spec: H 255, 780M, OCuLink, USB4, dual 2.5GbE, 2× upgradable DDR5 SODIMM).
3. For 8845HS, K8 Plus @ $489.99 beats MN56 8745HS @ $876.82 by $390.
4. Reset 64GB SODIMM target to $600-680 (Timetec $678.99 is current best).
5. Drop 128GB (2×64GB) SODIMM from planning — vaporware; ceiling is 2×48GB.
