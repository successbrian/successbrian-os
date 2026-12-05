# K12, DDR5, FIREBAT Pricing — Aug 19, 2026 (10:35 CDT refresh)

Live-captured via browser (gmktec.com, firebatpc.com, newegg.com) + eBay Browse API BIN sweep (ddr5_nvme_price_sweep.py --store, 10:29-10:31). web_search/web_extract still useless for pricing.

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M) — UNCHANGED

| Config | Sale | Regular | SKU |
|--------|------|---------|-----|
| **Barebone (No DDR & SSD & OS)** | **$379.99** | $559.99 | K12-7-00S |
| 32GB RAM + 1TB SSD | $809.99 | $899.99 | — |
| 64GB RAM + 1TB SSD | $1,149.99 | $1,399.99 | — |

Shopify JSON confirmed: `price_min=37999`, `price_max=114999`, `compare_at=55999`. OCuLink, 3× M.2 2280 PCIe 4.0, dual 2.5GbE, Wi-Fi 6E, dual DDR5-5600 SODIMM (MAX 128GB).

**Buy more save more:** BUY 2 = $15 off → $744.98/pair ($372.49 ea); BUY 3 = $25 off → $1,114.97; BUY 5 = $50 off → $1,849.95.

**"⚡Price increase coming soon" banner STILL live (day 6+).** Siblings unchanged: K8 Plus 8845HS $489.99, K11 8945HS $509.99, M6 Ultra 7640HS $269.99, EVO-X2 $1,999.99, EVO-X3 $3,799.99.

**Newegg (INTRADAY DROP):** K12 32GB+512GB = **$689.99** (was $719.99 at 06:06 — $30 drop). Direct from GMKtec, free ship. No barebone on Newegg.

## DDR5 SODIMM — eBay floor STABILIZED (flat 2 days)

**eBay (BIN, live sweep 10:29-10:31):**
| Kit | Floor | Avg | n clean | vs Aug 18 |
|-----|-------|-----|---------|-----------|
| 64GB (2x32GB) | **$570.00** (Micron/Crucial open-box) | $838 | 114 | FLAT |
| 96GB (2x48GB) | **$969.99** (Crucial used) | $1,319 | 42 | FLAT |
| 48GB (2x24GB) | $524.98 | $728 | 65 | — |
| 32GB (2x16GB) | $318.99 | $515 | 105 | — |
| 32GB single | $280.50 | $415 | 109 | — |
| 16GB single | $129.00 | $225 | 140 | — |

**11-day floor trend (min_price):** 64GB $749.99 (Aug 8) → $674.95 (Aug 14) → $570.00 (Aug 18) → **$570.00 (Aug 19, flat)**. 96GB $1,299 (Aug 8) → $1,099.98 (Aug 14) → $969.99 (Aug 18) → **$969.99 (flat)**. The -24%/-25% slide has plateaued for 2 days — floor likely near-term bottom.

**Amazon NEW:** flat (06:06: Timetec $700.99, TEAMGROUP $800.99, Crucial $914.99). eBay open-box still ~$131 under cheapest Amazon-new.

**128GB (2x64GB) SODIMM = STILL VAPORWARE.** No single 64GB sticks exist; ceiling 2x48GB (96GB) @ $969.99.

## FIREBAT (firebatpc.com) — UNCHANGED

| Model | CPU | Price |
|-------|-----|-------|
| MN56 | 8745HS | $876.82 |
| MN56 | H 255 | $827.81 |

Both "regular price" (no sale). No MN56 barebone. No $550 MN56.

## Scenario Math (Aug 19 10:35)

- **Wave 1 — 2× K12 @ $1,100/pair:** 2× barebone $379.99 = $759.98 ($744.98 w/ BUY2) → **$340-355 UNDER budget** ✅ (config'd 32GB+1TB would be $1,619.98 — over)
- **Wave 2 — 2× K12 @ $250/machine:** INFEASIBLE (floor $379.99, $130 over).
- **FIREBAT MN56 @ $550:** INFEASIBLE ($827.81–$876.82).
- **Combined 6-machine:**
  - 6× K12 barebone = $2,279.94 (or $2,229.94 w/ BUY3×2 / BUY5+1) — no RAM/SSD.
  - +64GB RAM ×6 (eBay $570-639) = +$3,420-3,834 → **$5,700-6,114** (no storage; +$360-450 for 1TB NVMe ×6 → ~$6,060-6,564).
  - vs 6× K12 32GB+1TB config'd = $4,859.94 (half the RAM, storage incl.).
  - vs 6× Newegg K12 32GB+512GB = $4,139.94 (half the RAM, 512GB incl.).

## Buying Windows & Recommendations

1. **K12 barebone @ $379.99 = BUY NOW.** Price-increase banner day 6+. BUY 2 = $372.49/ea. This is the value floor.
2. **64GB SODIMM = eBay open-box $570 (Micron/Crucial) is the buy; floor has plateaued 2 days.** Don't chase lower — the $750→$570 slide has flattened. Matched-brand $570-700.
3. **Newegg K12 32GB+512GB dropped $30 to $689.99** — if you want config'd, this beats gmktec 32GB+1TB ($809.99) by $120 for 512GB less storage; gmktec barebone + DIY still wins for max-RAM.
4. **Kill "$250 K12 barebone" + "$550 FIREBAT MN56" targets** — permanent.
5. **Drop 128GB (2x64GB) SODIMM** — vaporware. 96GB (2x48GB) @ $969.99 is the ceiling.
6. **For 8845HS:** K8 Plus $489.99 still beats FIREBAT MN56 8745HS $876.82 by $387.
