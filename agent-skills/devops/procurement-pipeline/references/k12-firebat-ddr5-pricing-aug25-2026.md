# K12, DDR5, FIREBAT Pricing — Aug 25, 2026 (daily analysis)

Live-captured via browser (gmktec.com, firebatpc.com) + eBay Browse API BIN sweep (`ddr5_nvme_price_sweep.py --store`, 10:24-10:27). web_search/web_extract still useless for pricing.

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M) — UNCHANGED

| Config | Sale | Regular | SKU |
|--------|------|---------|-----|
| **Barebone (No DDR & SSD & OS)** | **$379.99** | $559.99 | K12-7-00S |

**"⚡Price increase coming soon" banner STILL live (day 12+).** BUY 2 = $15 off → $744.98/pair; BUY 3 = $25 off; BUY 5 = $50 off.

Sibling floors unchanged: K8 Plus 8845HS $489.99, M6 Ultra 7640HS $269.99, EVO-X1 Pro (HX 470) $1,599.99.

**Newegg:** K12 32GB+512GB last confirmed $689.99 (Aug 21) — not re-checked this run (bot-detection flaky). No barebone on Newegg.

## DDR5 SODIMM — 64GB floor TICKED DOWN, median UP (mixed signal)

**eBay (BIN, live sweep 10:24-10:25):**
| Kit | Floor | Median | vs Aug 22 |
|-----|-------|--------|-----------|
| 64GB (2x32GB) | **$550.00** (mixed-brand) | $936.00 | floor -$80 (was $630) / median +$96 (was $840) |
| 96GB (2x48GB) | **$1,250.00** | $1,632.00 | **+$50 floor / RISING** |
| 48GB (2x24GB) | $524.98 | $799.99 | flat |
| 32GB (2x16GB) kit | $325.00 | $609.98 | +$25 floor |
| 32GB single | $280.00 | $489.99 | flat |
| 16GB single | $149.99 | $244.99 | flat |

**64GB floor trend (min_price):** $749.99 (Aug 8) → $674.95 (Aug 14) → $570 (Aug 18) → $570 (Aug 19) → $634 (Aug 21) → $630 (Aug 22) → **$550 (Aug 25)**. The $550 floor is a MIXED-brand kit ("Samsung + Kingston" in one kit). Matched-brand floor is $639.99 (Lenovo Axiom OEM), then TeamGroup $674.95, Mushkin $700, Dell/Samsung $749.99. Median rose $840→$936 — the bulk of the market is NOT getting cheaper, only a mixed-brand outlier pulled the floor down.

**96GB floor trend — clear riser:** $999.99 (Aug 21) → $1,124.98 (Aug 22) → $1,200 (Aug 24) → **$1,250 (Aug 25)**. +25% in 4 days. Ceiling tier is climbing fast.

**128GB (2x64GB) SODIMM = STILL VAPORWARE.** No single 64GB sticks exist; ceiling 2x48GB (96GB) @ $1,250.

**Amazon NEW:** last checked Aug 19 (flat): Timetec $700.99, TEAMGROUP $800.99, Crucial $914.99.

**NVMe (bonus):** 1TB min **$75.00** (was $94.99 Aug 21), median $139.99. 2TB min $159.64. 4TB min $300.00.

## FIREBAT (firebatpc.com) — UNCHANGED

| Model | CPU | Price |
|-------|-----|-------|
| MN56 | 8745HS | $876.82 |
| MN56 | H 255 | $827.81 |

Both "regular price" (no sale). No MN56 barebone. No $550 MN56.

## Scenario Math (Aug 25 10:27)

- **Wave 1 — 2× K12 @ $1,100/pair:** 2× barebone $379.99 = $759.98 ($744.98 w/ BUY2) → **$340-355 UNDER budget** ✅
- **Wave 2 — 2× K12 @ $250/machine:** INFEASIBLE (floor $379.99, $130 over).
- **FIREBAT MN56 @ $550:** INFEASIBLE ($827.81–$876.82).
- **Combined 6-machine (all K12 barebone + DIY):**
  - 6× K12 barebone = $2,279.94 ($2,229.94 w/ BUY5+1) — no RAM/SSD.
  - +64GB RAM ×6 (mixed floor $550 / matched $640) = +$3,300–$3,840
  - +1TB NVMe ×6 ($75 floor) = +$450 → **$5,980–$6,520 total (floor)** — ~$100/machine cheaper than Aug 21.
  - vs 6× K12 32GB+1TB config'd = $4,859.94 (half RAM, storage incl.).
  - vs 6× Newegg K12 32GB+512GB = $4,139.94 (half RAM, 512GB incl.).

## Buying Windows & Recommendations

1. **K12 barebone @ $379.99 = BUY NOW.** Banner day 12+. BUY 2 = $372.49/ea. Machine floor has held for 2+ weeks — the price increase banner says it won't hold forever.
2. **64GB SODIMM = WATCH, not panic.** Floor ticked down to $550 (mixed-brand) but matched-brand holds $640+ and median is RISING ($936). The $550 is an outlier; budget $640-675 for matched-brand. No evidence of a broad retreat yet.
3. **96GB SODIMM = BUY NOW if 96GB nodes are on the roadmap.** +25% in 4 days ($999→$1,250). This is the clearest rising line in the whole dataset.
4. **Kill "$250 K12 barebone" + "$550 FIREBAT MN56" targets** — permanent.
5. **Drop 128GB (2x64GB) SODIMM** — still vaporware. 96GB (2x48GB) is the ceiling.
6. **For 8845HS:** K8 Plus $489.99 still beats FIREBAT MN56 8745HS $876.82 by $387.
7. **1TB NVMe floor softened** ($95 → $75) — if DIY-building, NVMe is a small tailwind now.
