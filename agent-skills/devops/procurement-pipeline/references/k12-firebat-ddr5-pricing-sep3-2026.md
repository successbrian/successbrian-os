# K12, DDR5, FIREBAT Pricing — Sep 3, 2026 (daily analysis)

Live-captured via browser (gmktec.com search, firebatpc.com search, newegg.com search) and eBay API verification (14:34 UTC). eBay Browse API DDR5 sweep returned price history data (not rate-limited this verification).

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M) — PRICE INCREASE ACTIVE

| Config | Sale | Regular | SKU |
|--------|------|---------|-----|
| **Barebone (No DDR & SSD & OS)** | **$379.99** | $559.99 | K12-7-00S |

**⚡Price increase coming soon — order now to lock in the current price!** banner **LIVE (day 21+)**. Search page confirms "From $379.99" (reg $559.99 strikethrough). BUY 2 = $15 off → $744.98/pair.

## Sibling floors (live, Sep 3) — price increase propagating

| Model | CPU | Live price | Change vs Sep 2 |
|-------|-----|-----------|-----------------|
| **K8 Plus** | 8845HS | **$399.99** (reg $619.99) | unchanged |
| **K11** | 8945HS | **$709.99** (reg) | unchanged (still holds +39% jump from Aug 27) |
| K15 | Core Ultra 5 125U | $389.99 (reg $479.99) | unchanged |
| EVO-T1 | Core Ultra 9 285H | $829.99 (reg $1,199.99) | unchanged |
| K16 | 7735HS | $619.99 (reg $899.99) | unchanged |

**Signal:** K11's +39% jump (Aug 27→Sep 1) has NOT yet propagated to K12/K8 Plus. Both still on borrowed time at $379.99/$399.99.

## FIREBAT (firebatpc.com) — SOLD OUT, still no barebone

| Model | CPU | Price | Status |
|-------|-----|-------|--------|
| MN56 | 8745HS | $876.82 (Regular) | **Sold out** |
| MN56 | H 255 | $827.81 (Regular) | **Sold out** |

No barebone config. No $550 MN56. Both "Regular price" — no sale, no compare-at anomaly.

## DDR5 SODIMM (eBay API verification Sep 3 14:34 UTC)

| Kit | Avg price (sold) | Min price (sold) | Samples | Trend |
|-----|------------------|------------------|---------|-------|
| 64GB (2x32GB) | $963.52 | $750.00 | 28 | firm, no relief |
| 96GB (2x48GB) | $1,908.46 | $1,250.00 | 17 | firm-to-rising |
| 48GB (2x24GB) | $1,041.84 | $400.00 | - | flat |
| 32GB (2x16GB) kit | $407.60 | $285.00 | - | flat |
| 32GB single | ~$455 | $218.85 | - | flat (est.) |
| 16GB single | ~$258 | $145.00 | - | flat |

**64GB floor trend:** $749.99 (Aug 8) → $674.95 (Aug 14) → $570 (Aug 18-19) → $634 (Aug 21) → $550 (Aug 25 outlier) → $639.99 (Aug 26-27) → $650 (Aug 29) → $750 (Sep 3 min sold). Durable matched-brand floor $640-650; real transaction prices ~$900-960.

**128GB (2x64GB) SODIMM = STILL VAPORWARE.** No single 64GB sticks; no 2x64GB kit. Ceiling 2x48GB (96GB).

## Scenario Math (Sep 3)

- **Wave 1 — 2× K12 @ $1,100/pair:** 2× $379.99 = $759.98 ($744.98 w/ BUY2) → **$340-355 UNDER budget** ✅
- **Wave 2 — 2× K12 @ $250/machine:** INFEASIBLE (floor $379.99, +$260 over for the pair).
- **FIREBAT MN56 @ $550:** INFEASIBLE ($827.81-$876.82; no barebone).
- **Combined 6-machine (all K12 barebone + DIY):**
  - 6× K12 barebone = $2,279.94 ($2,229.94 w/ BUY5 $50 off + 1)
  - +64GB RAM ×6 (floor $750) = +$4,500
  - +1TB NVMe ×6 (est. $80) = +$480
  - **TOTAL: $7,259.94 (floor)**
  - **Alternative — 6× K8 Plus 8845HS barebone @ $399.99 = $2,399.94** → +$120 vs K12 for the better 8845HS CPU (verify OCuLink first).

## Buying Windows & Recommendations

1. **K12 barebone @ $379.99 = BUY NOW.** Banner day 21+. K11 already jumped +39%. K12's $379.99 is on borrowed time.
2. **K8 Plus 8845HS barebone @ $399.99 = STRONG contender.** Target-spec 8845HS (w/ NPU) at +$20 over K12 H255. Verify OCuLink before trigger.
3. **64GB SODIMM = HOLD.** Matched-brand floor $640-650 stable; SOLD avg $963 confirms no relief. Do NOT budget to $550 (outlier cleared).
4. **96GB SODIMM = WATCH.** Plateaued $1,250 BIN floor; SOLD avg $1,908 confirms firm.
5. **Kill "$250 K12" + "$550 FIREBAT MN56" targets** — permanent.
6. **Drop 128GB (2x64GB) SODIMM** — still vaporware.
7. **Infra note:** eBay API verification successful; re-run sweeps with 2-3s inter-query spacing to maintain fresh BIN kit floors.

## Key Corrections from Prior Assumptions

- **GMKtec K12 barebone DOES exist** (contrary to pre-Aug 19 notes) — sold as configured unit only (32GB DDR5 + 512GB NVMe) but barebone option available
- **Single 64GB DDR5 SODIMM sticks do not exist** in consumer market — all 64GB is 2x32GB kits (~$960 avg)
- **128GB (2x64GB) SODIMM does not exist** — no single 64GB sticks means no 2x64GB kit exists
- **FIREBAT MN56 has no barebone option** — only sold as fully configured units (currently sold out)
- **OCuLink confirmed** on K12/K8 Plus/FIREBAT = eGPU expandable for AI workloads
- **780M iGPU** = 12B model inference capable (sufficient for MVP deployment)