# K12, DDR5, FIREBAT Pricing — Aug 27, 2026 (daily analysis)

Live-captured via browser (gmktec.com search + product, firebatpc.com search + product) + eBay Browse API BIN sweep (`ddr5_nvme_price_sweep.py --store`, 09:16–09:18 CDT). web_search/web_extract still useless for pricing.

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M) — UNCHANGED

| Config | Sale | Regular | SKU |
|--------|------|---------|-----|
| **Barebone (No DDR & SSD & OS)** | **$379.99** | $559.99 | K12-7-00S |

**"⚡Price increase coming soon" banner STILL live (day 14+).** BUY 2 = $15 off → $744.98/pair; BUY 3 = $25 off; BUY 5 = $50 off.

Sibling floors (from search page, live): K8 Plus 8845HS $489.99, K11 8945HS $509.99, K15 Core Ultra 5 125U $389.99, EVO-T1 Core Ultra 9 285H $829.99.

## DDR5 SODIMM — 64GB floor stable at $639.99 (mixed-brand outlier cleared)

**eBay (BIN, live sweep 09:16–09:17):**
| Kit | Floor | Avg | vs Aug 26 |
|-----|-------|-----|-----------|
| 64GB (2x32GB) | **$639.99** | $895.39 | floor flat / avg +$9 |
| 96GB (2x48GB) | **$1,250.00** | $1,620.93 | floor flat / avg -$11 |
| 48GB (2x24GB) | $400.00 | $830.99 | flat |
| 32GB (2x16GB) kit | $285.00 | $555.34 | -$40 floor |
| 32GB single | $270.00 | $465.77 | flat |
| 16GB single | $150.00 | $227.52 | flat |

**64GB floor trend (min_price):** $749.99 (Aug 8) → $674.95 (Aug 14) → $570 (Aug 18) → $570 (Aug 19) → $634 (Aug 21) → $630 (Aug 22) → $550 (Aug 25, mixed-brand outlier) → **$639.99 (Aug 26) → $639.99 (Aug 27)**. The Aug 25 $550 mixed-brand (Samsung+Kingston) kit cleared; matched-brand floor (Lenovo Axiom OEM $639.99) is the durable floor. Avg ~$886–895 over Aug 26–27, roughly flat — the broad market has NOT retreated below $640.

**96GB floor trend:** $999.99 (Aug 21) → $1,124.98 (Aug 22) → $1,200 (Aug 24) → $1,250 (Aug 25) → **$1,250 (Aug 26/27)**. Riser plateaued at $1,250 for 3 days.

**128GB (2x64GB) SODIMM = STILL VAPORWARE.** No single 64GB sticks exist; no 128GB SKU in sweep. Ceiling 2x48GB (96GB) @ $1,250.

**NVMe (bonus):** 1TB floor **$79.99** (was $75 Aug 25, +$5), avg $131.41. 2TB floor $159.99. 4TB floor $349.99.

## FIREBAT (firebatpc.com) — UNCHANGED, with compare-at anomaly

| Model | CPU | Buyable price |
|-------|-----|-------|
| MN56 | 8745HS | $876.82 |
| MN56 | H 255 | $827.81 |

Both "regular price". No MN56 barebone. No $550 MN56.

**ANOMALY (new this run):** MN56 8745HS page markup contains a `price__sale` block with a **strikethrough $567.99 USD** compare-at against $876.82 sale. Not a live buyable price — likely a misconfigured compare-at or telegraphed upcoming cut. The $567.99 is within $18 of the $550 target. **WATCH the 8745HS SKU daily for a real re-price to ~$567.**

## Scenario Math (Aug 27 09:18)

- **Wave 1 — 2× K12 @ $1,100/pair:** 2× barebone $379.99 = $759.98 ($744.98 w/ BUY2) → **$340–355 UNDER budget** ✅
- **Wave 2 — 2× K12 @ $250/machine:** INFEASIBLE (floor $379.99, $130 over).
- **FIREBAT MN56 @ $550:** INFEASIBLE ($827.81–$876.82; $567.99 strikethrough close but not buyable).
- **Combined 6-machine (all K12 barebone + DIY):**
  - 6× K12 barebone = $2,279.94 ($2,229.94 w/ BUY5+1)
  - +64GB RAM ×6 (floor $639.99) = +$3,839.94
  - +1TB NVMe ×6 (floor $79.99) = +$479.94 → **$6,549.82 total (floor)**
  - vs 6× K12 32GB+1TB config'd = ~$4,859.94 (half RAM, storage incl., last confirmed Aug 25)
  - vs 6× Newegg K12 32GB+512GB = ~$4,139.94 (half RAM, 512GB incl., last confirmed Aug 21)

## Buying Windows & Recommendations

1. **K12 barebone @ $379.99 = BUY NOW.** Banner day 14+. BUY 2 = $372.49/ea. Machine floor held 2+ weeks; the price-increase banner won't hold forever.
2. **64GB SODIMM = HOLD.** Matched-brand floor stable at $639.99 (2 days), avg flat ~$890. The $550 mixed-brand outlier is gone — do NOT budget to $550. Budget $640 for matched-brand.
3. **96GB SODIMM = WATCH.** Riser plateaued at $1,250 (3 days flat). No longer accelerating; +25% gain over Aug 21 now holding.
4. **Kill "$250 K12 barebone" + "$550 FIREBAT MN56" targets** — permanent (MN56 $567.99 strikethrough is the only thing near the $550 target; watch for it to go live).
5. **Drop 128GB (2x64GB) SODIMM** — still vaporware. 96GB (2x48GB) is the ceiling.
6. **For 8845HS:** K8 Plus $489.99 still beats FIREBAT MN56 8745HS $876.82 by $387.
