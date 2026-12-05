# K12, DDR5, FIREBAT Pricing — Sep 2, 2026 (daily analysis)

Live-captured via browser (gmktec.com search, firebatpc.com search). DDR5 BIN kit floors = last clean eBay Browse API capture (Aug 27, sweep still 429-limited). DDR5 **SOLD** listings refreshed this morning (Sep 2 08:05-08:10 via price_historian_sweep) — used as a second read on trend.

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M) — UNCHANGED

| Config | Sale | Regular | SKU |
|--------|------|---------|-----|
| **Barebone (No DDR & SSD & OS)** | **$379.99** | $559.99 | K12-7-00S |

**"⚡Price increase coming soon — order now to lock in the current price!" banner STILL live (day 20+).** Search page confirms "From $379.99" (reg $559.99 strikethrough). BUY 2 = $15 off → $744.98/pair; BUY 3 = $25 off; BUY 5 = $50 off.

## Sibling floors (live, Sep 2) — no new movement

| Model | CPU | Live price | Change vs Sep 1 |
|-------|-----|-----------|-----------------|
| **K8 Plus** | 8845HS | **$399.99** (reg $619.99) | unchanged |
| **K11** | 8945HS | **$709.99** (reg) | unchanged (still holds +39% jump) |
| K15 | Core Ultra 5 125U | $389.99 (reg $479.99) | unchanged |
| EVO-T1 | Core Ultra 9 285H | $829.99 (reg $1,199.99) | unchanged |
| K16 | 7735HS | $619.99 (reg $899.99) | unchanged |

**Signal:** Banner still live (day 20+). K11's +39% jump (Aug 27→Sep 1) has NOT yet propagated to K12/K8 Plus. Both still on borrowed time at $379.99/$399.99.

## FIREBAT (firebatpc.com) — UNCHANGED, still no barebone

| Model | CPU | Price |
|-------|-----|-------|
| MN56 | 8745HS | $876.82 (Regular) |
| MN56 | H 255 | $827.81 (Regular) |

No barebone config. No $550 MN56. Both "Regular price" — no sale, no compare-at anomaly.

## DDR5 SODIMM (BIN floors Aug 27 + SOLD refresh Sep 2)

| Kit | BIN floor | BIN avg | SOLD avg (Sep 2) | Trend |
|-----|-----------|---------|------------------|-------|
| 64GB (2x32GB) | $639.99 | ~$895 | **$931.45** | firm, no relief |
| 96GB (2x48GB) | $1,250 | ~$1,621 | **$1,732.25** | firm-to-rising |
| 48GB (2x24GB) | $400 | ~$831 | $1,041.84 | flat |
| 32GB (2x16GB) kit | $285 | ~$555 | $407.60 (single-32GB read) | flat |

**64GB floor trend:** $749.99 (Aug 8) → $674.95 (Aug 14) → $570 (Aug 18-19) → $634 (Aug 21) → $550 (Aug 25 outlier) → $639.99 (Aug 26-27) → $650 (Aug 29). Durable matched-brand floor $640-650. SOLD avg $931 confirms the $639.99 floor is NOT the typical transacted price — real buyers pay ~$900-930.

**128GB (2x64GB) SODIMM = STILL VAPORWARE.** No single 64GB sticks; no 2x64GB kit. Ceiling 2x48GB (96GB).

## Scenario Math (Sep 2 — unchanged)

- **Wave 1 — 2× K12 @ $1,100/pair:** 2× $379.99 = $759.98 ($744.98 w/ BUY2) → **$340-355 UNDER budget** ✅
- **Wave 2 — 2× K12 @ $250/machine:** INFEASIBLE (floor $379.99, +$260 over for the pair).
- **FIREBAT MN56 @ $550:** INFEASIBLE ($827.81-$876.82; no barebone).
- **Combined 6-machine (all K12 barebone + DIY):**
  - 6× K12 barebone = $2,279.94 ($2,229.94 w/ BUY5 $50 off + 1)
  - +64GB RAM ×6 (floor $639.99) = +$3,839.94
  - +1TB NVMe ×6 (floor $79.99) = +$479.94 → **$6,549.82 total (floor)**
  - **Alternative — 6× K8 Plus 8845HS barebone @ $399.99 = $2,399.94** → +$120 vs K12 for the better 8845HS CPU (verify OCuLink first).

## Buying Windows & Recommendations (unchanged from Sep 1)

1. **K12 barebone @ $379.99 = BUY NOW.** Banner day 20+. K11 already jumped +39%. K12's $379.99 is on borrowed time.
2. **K8 Plus 8845HS barebone @ $399.99 = STRONG contender.** Target-spec 8845HS (w/ NPU) at +$20 over K12 H255. Verify OCuLink before trigger.
3. **64GB SODIMM = HOLD.** Matched-brand floor $640-650 stable; SOLD avg $931 confirms no relief. Do NOT budget to $550 (outlier cleared).
4. **96GB SODIMM = WATCH.** Plateaued $1,250 BIN floor; SOLD avg $1,732 confirms firm.
5. **Kill "$250 K12" + "$550 FIREBAT MN56" targets** — permanent.
6. **Drop 128GB (2x64GB) SODIMM** — still vaporware.
7. **Infra note:** eBay BIN kit sweep still 429 rate-limited. Re-run `ddr5_nvme_price_sweep.py --store` with 2-3s inter-query spacing to refresh BIN kit floors. SOLD sweep (`price_historian_sweep.py`) is running clean.
