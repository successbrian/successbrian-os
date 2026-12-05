# K12, DDR5, FIREBAT Pricing — Aug 21, 2026 (daily analysis)

Live-captured via browser (gmktec.com, firebatpc.com, newegg.com) + eBay Browse API BIN sweep (`ddr5_nvme_price_sweep.py --store`, 11:55-11:57). web_search/web_extract still useless for pricing.

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M) — UNCHANGED

| Config | Sale | Regular | SKU |
|--------|------|---------|-----|
| **Barebone (No DDR & SSD & OS)** | **$379.99** | $559.99 | K12-7-00S |
| 32GB RAM + 1TB SSD | $809.99 | $899.99 | — |
| 64GB RAM + 1TB SSD | $1,149.99 | $1,399.99 | — |

**"⚡Price increase coming soon" banner STILL live (day 8+).** BUY 2 = $15 off → $744.98/pair; BUY 3 = $25 off; BUY 5 = $50 off.

**Newegg:** K12 32GB+512GB = **$689.99** (list $719.99, "Save 16%", Direct from GMKtec) — HOLDING at the Aug 19 intraday drop. No barebone on Newegg. K11 8945HS 32GB+1TB = $899.99.

## DDR5 SODIMM — eBay floor TICKED UP (+$64 on 64GB)

**eBay (BIN, live sweep 11:55-11:56):**
| Kit | Floor | Avg | vs Aug 19 |
|-----|-------|-----|-----------|
| 64GB (2x32GB) | **$634.00** | $851.90 | **+$64 UP** (was $570) |
| 96GB (2x48GB) | **$1,000.00** | $1,488.15 | +$30 UP (was $969.99) |
| 48GB (2x24GB) | $524.98 | $796.67 | flat |
| 32GB (2x16GB) kit | $300.00 | $522.46 | — |
| 32GB single | $280.50 | $425.74 | — |
| 16GB single | $150.00 | $236.03 | — |

**14-day floor trend (min_price):** 64GB $749.99 (Aug 8) → $674.95 (Aug 14) → $570.00 (Aug 18) → $570.00 (Aug 19 flat) → **$634.00 (Aug 21, +11%)**. The 2-day plateau has BROKEN UPWARD. DDR5 price increase is now visible on the eBay floor, not just Amazon retail.

**Amazon NEW:** last checked Aug 19 (flat): Timetec $700.99, TEAMGROUP $800.99, Crucial $914.99. Retail was already rising (DDR5 hike); expect it to hold or climb.

**128GB (2x64GB) SODIMM = STILL VAPORWARE.** No single 64GB sticks exist; ceiling 2x48GB (96GB) @ $1,000.00.

**1TB NVMe (bonus):** min $94.99, avg $135.28 (live). 2TB min $147.03.

## FIREBAT (firebatpc.com) — UNCHANGED

| Model | CPU | Price |
|-------|-----|-------|
| MN56 | 8745HS | $876.82 |
| MN56 | H 255 | $827.81 |

Both "regular price" (no sale). No MN56 barebone. No $550 MN56.

Sibling datapoint: AM02 8745HS/R5 7640HS now on sale $507.64 (was $607.64); AM02 H 255 $542.09 (was $742.90).

## Scenario Math (Aug 21 11:57)

- **Wave 1 — 2× K12 @ $1,100/pair:** 2× barebone $379.99 = $759.98 ($744.98 w/ BUY2) → **$340-355 UNDER budget** ✅
- **Wave 2 — 2× K12 @ $250/machine:** INFEASIBLE (floor $379.99, $130 over).
- **FIREBAT MN56 @ $550:** INFEASIBLE ($827.81–$876.82).
- **Combined 6-machine (all K12 barebone + DIY):**
  - 6× K12 barebone = $2,279.94 ($2,229.94 w/ BUY5+1) — no RAM/SSD.
  - +64GB RAM ×6 (eBay floor $634) = +$3,804 → **$6,083.94**
  - +1TB NVMe ×6 ($94.99 floor) = +$569.94 → **$6,653.88 total (floor)**
  - Matched-brand RAM ($640-700) + avg SSD ($135) → **$7,241.62**.
  - vs 6× K12 32GB+1TB config'd = $4,859.94 (half RAM, storage incl.).
  - vs 6× Newegg K12 32GB+512GB = $4,139.94 (half RAM, 512GB incl.).

## Buying Windows & Recommendations

1. **K12 barebone @ $379.99 = BUY NOW.** Price-increase banner day 8+. BUY 2 = $372.49/ea. The machine-side value floor is holding — but the RAM it needs is NOT.
2. **64GB SODIMM = the buy window is closing.** eBay floor broke UP from $570→$634 (+11%) overnight. If you're going to build K12 nodes with max RAM, BUY RAM NOW — don't wait for a lower floor that isn't coming. Matched-brand $634-700.
3. **Newegg K12 32GB+512GB $689.99 = best config'd path** if you want turnkey (beats gmktec 32GB+1TB by $120).
4. **Kill "$250 K12 barebone" + "$550 FIREBAT MN56" targets** — permanent.
5. **Drop 128GB (2x64GB) SODIMM** — vaporware. 96GB (2x48GB) @ $1,000 is the ceiling (also ticking up).
6. **For 8845HS:** K8 Plus $489.99 still beats FIREBAT MN56 8745HS $876.82 by $387.
