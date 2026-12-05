# K12, DDR5, FIREBAT Pricing — Aug 31, 2026 (daily analysis)

Live-captured via browser (gmktec.com search + product pages, firebatpc.com search) + eBay Browse API. **eBay Browse API returned 429 "Too many requests" on ALL DDR5/NVMe queries today** (rate-limit exhausted by the burst sweep) — DDR5 figures below are from the last clean captures: Aug 27 (`ddr5_nvme_price_sweep.py`, kit2x32 SKUs) and Aug 29 (`price_historian_sweep.py`, `ddr5_64gb_5600_sodimm` SKU). Trend is flat, so 2-day-old data is representative.

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M) — UNCHANGED

| Config | Sale | Regular | SKU |
|--------|------|---------|-----|
| **Barebone (No DDR & SSD & OS)** | **$379.99** | $559.99 | K12-7-00S |

**"⚡Price increase coming soon" banner STILL live (day 18+).** BUY 2 = $15 off → $744.98/pair; BUY 3 = $25 off; BUY 5 = $50 off. Specs on product page: OCulink Port | 3× M.2 2280 PCIe 4.0 | 2× 2.5G LAN + Wi-Fi 6E + BT 5.2.

## 🆕 NEW FINDING — K8 Plus 8845HS barebone dropped to $399.99

**GMKtec K8 Plus (8845HS) now has a Barebone config at $399.99 (reg $619.99).** Previously floor was $489.99 (Aug 27). This is Brian's TARGET-SPEC CPU (8845HS, Radeon 780M, has NPU) at only **$20 over the K12 H 255 barebone**. OCuLink unconfirmed this session — MUST verify before treating as K12-equivalent (Brian's spec requires OCuLink for future eGPU).

Sibling floors (search page, live): K8 Plus 8845HS $399.99 (barebone), K15 Core Ultra 5 125U $389.99, EVO-T1 Core Ultra 9 285H $829.99, **K11 8945HS $709.99 (UP from $509.99 Aug 27 — price increase now TAKING EFFECT on sibling models; K12 could be next).**

## DDR5 SODIMM — 64GB floor ~$640-650 (stable), 96GB plateaued

**eBay (BIN; 429 rate-limited today, figures = Aug 27/29):**
| Kit | Floor | Avg | Trend |
|-----|-------|-----|-------|
| 64GB (2x32GB) | **$639.99** (kit2x32) / **$650** (historian) | ~$883-895 | flat |
| 96GB (2x48GB) | **$1,250** | ~$1,600 | plateaued 4+ days |
| 48GB (2x24GB) | $400.00 | $830.99 | flat |
| 32GB (2x16GB) kit | $285.00 | $555.34 | flat |
| 32GB single | $218.85 | $455.46 | flat |
| 16GB single | $145.00 | $257.88 | flat |

**64GB floor trend:** $749.99 (Aug 8) → $674.95 (Aug 14) → $570 (Aug 18-19) → $634 (Aug 21) → $630 (Aug 22) → $550 (Aug 25 outlier) → $639.99 (Aug 26-27) → $650 (Aug 29). Durable matched-brand floor $640-650. Avg ~$883-895.

**128GB (2x64GB) SODIMM = STILL VAPORWARE.** No single 64GB sticks exist; no 128GB SKU. Ceiling 2x48GB (96GB) @ $1,250.

## FIREBAT (firebatpc.com) — UNCHANGED, compare-at anomaly GONE

| Model | CPU | Price |
|-------|-----|-------|
| MN56 | 8745HS | $876.82 |
| MN56 | H 255 | $827.81 |

Both "Regular price". No MN56 barebone. No $550 MN56. **The Aug 27 $567.99 strikethrough compare-at anomaly has CLEARED** — search card now shows plain "Regular price $876.82 USD", no sale/strikethrough. The telegraphed re-price to ~$567 did NOT materialize.

## Scenario Math (Aug 31)

- **Wave 1 — 2× K12 @ $1,100/pair:** 2× barebone $379.99 = $759.98 ($744.98 w/ BUY2) → **$340-355 UNDER budget** ✅
- **Wave 2 — 2× K12 @ $250/machine:** INFEASIBLE (floor $379.99, $260 over budget for the pair).
- **FIREBAT MN56 @ $550:** INFEASIBLE ($827.81-$876.82; no $567.99 compare-at anymore).
- **Combined 6-machine (all K12 barebone + DIY):**
  - 6× K12 barebone = $2,279.94 ($2,229.94 w/ BUY5 $50 off + 1)
  - +64GB RAM ×6 (floor $639.99) = +$3,839.94
  - +1TB NVMe ×6 (floor $79.99) = +$479.94 → **$6,549.82 total (floor)**
  - **NEW alternative — 6× K8 Plus 8845HS barebone @ $399.99 = $2,399.94** → +$120 vs K12 for the better 8845HS CPU (verify OCuLink first).

## Buying Windows & Recommendations

1. **K12 barebone @ $379.99 = BUY NOW.** Banner day 18+. Held 2.5+ weeks. **K11 8945HS already jumped $509.99 → $709.99 — the price-increase banner is now taking effect on siblings; K12's $379.99 is on borrowed time.**
2. **🆕 K8 Plus 8845HS barebone @ $399.99 = STRONG contender.** Target-spec 8845HS CPU (w/ NPU) at $20 over K12 H255. Verify OCuLink before pulling trigger — if present, this beats K12 for Brian's inference spec.
3. **64GB SODIMM = HOLD.** Matched-brand floor $640-650 stable; avg ~$883-895 flat. Do NOT budget to $550 (outlier cleared).
4. **96GB SODIMM = WATCH.** Plateaued $1,250 (4+ days flat).
5. **Kill "$250 K12" + "$550 FIREBAT MN56" targets** — permanent (MN56 compare-at anomaly cleared).
6. **Drop 128GB (2x64GB) SODIMM** — still vaporware.
7. **Infra note:** today's eBay sweep hit 429 (burst rate-limit). Re-run `ddr5_nvme_price_sweep.py --store` with wider inter-query spacing (2-3s) to refresh DDR5.
