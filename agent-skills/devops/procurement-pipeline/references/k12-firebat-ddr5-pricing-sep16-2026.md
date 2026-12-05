# K12, DDR5, FIREBAT Pricing — Sep 16, 2026 (daily analysis)

Live-captured via browser (gmktec.com collection pages, newegg.com search) and DB verification (ecosystem_central.dealsdesk.price_reference).

## GMKtec K12 (Ryzen 7 H 255, Radeon 780M) — PRICE DROPPED, BANNER STILL LIVE

| Config | Sale | Regular | SKU | Notes |
|--------|------|---------|-----|-------|
| **Barebone (No DDR & SSD & OS)** | **$359.99** | $559.99 | K12-7-00S | Down from $379.99 on Sep 7 |

**⚡Price increase coming soon — order now to lock in the current price! banner LIVE (6+ weeks as of Sep 16).** Bulk discounts: BUY 2 = $15 off → $704.98/pair; BUY 5 = $50 off.

**Navigation note:** Direct product URL `/products/gmktec-k12-mini-pc-amd-ryzen-7-8745hs` returns 404. Access via `/collections/mini-pc` or `/collections/all` → click K12 listing. GMKtec variant labels may show "sold out" while Add to Cart is enabled (Shopify theme bug).

## Sibling floors (live, Sep 16)

| Model | CPU | Live price | Change vs Aug 31 |
|-------|-----|-----------|-----------------|
| **K8 Plus** | 8845HS | **$399.99** (reg $619.99) | unchanged |
| K11 | 8945HS | **$709.99** (reg) | unchanged |
| M6 Ultra | 7640HS | $269.99 (reg $399.99) | unchanged |
| EVO-X1 | AI 9 HX 370 | $1,149.99 (reg $1,399.99) | Add to Cart disabled — verify stock |

## FIREBAT (firebatpc.com) — MN56 CONFIRMED DISCONTINUED

- `/collections/mn56` returns **404** on Sep 16, 2026
- 8745HS variant was SOLD OUT ($876.82) as of Sep 7
- H 255 variant was $988.00 as of Sep 7 (up from $827.81 on Sep 3 — +$160 in 4 days)
- **Status: PERMANENTLY DEAD** — remove from procurement planning

## DDR5 SODIMM (Newegg + DB verification Sep 16)

### Newegg retail (64GB 2x32GB kits)
| Kit | Price | Notes |
|-----|-------|-------|
| PNY DDR5-5600 | **$729.99** | Lowest retail (verified Sep 7) |

### DB marketplace_listings (64GB DDR5, last 30d)
| Title | Price | Source | Date |
|-------|-------|--------|------|
| G.SKILL Trident Z5 Neo RGB 64GB DDR5-6000 (2x32GB) | $749.99 | jawa.gg | Sep 7 |
| Patriot Viper Venom 64GB (2x32GB) DDR5-6000 CL36 | $600.00 | jawa.gg | Aug 31 |

⚠️ DB listings may include desktop DIMMs mislabeled as SODIMMs. Newegg is the verified SODIMM source.

### eBay SOLD avg (last clean capture Sep 3)
| Kit | Avg price (sold) | Min price (sold) | Samples |
|-----|------------------|------------------|---------|
| 64GB (2x32GB) | $963.52 | $750.00 | 28 |

**64GB floor trend:** $640-650 eBay matched-brand floor stable since Aug 27. Newegg retail floor $729.99. SOLD avg ~$963 confirms real transaction prices ~$900-960. **No relief signal — DDR5 structural surge continues.**

**128GB (2x64GB) SODIMM = STILL VAPORWARE.** Crucial CT2K64G56C46S5 at $2,215.99 Newegg — specialty SKU, virtually no market.

## Scenario Math (Sep 16)

- **Wave 1 — 2× K12 @ $1,100/pair:** 2× $359.99 = $719.98 ($704.98 w/ BUY2) → **$395 UNDER budget** ✅
- **Wave 2 — 2× K12 @ $250/machine:** INFEASIBLE (floor $359.99, +$110/machine over)
- **FIREBAT MN56 @ $550:** INFEASIBLE — DISCONTINUED. Site 404. H 255 was $988 if restocked.
- **Combined 6-machine (all K12 barebone + DIY):**
  - 6× K12 barebone = $2,109.94 (BUY5 $50 off + 1)
  - +64GB RAM ×6 (Newegg floor $729.99) = +$4,379.94
  - +1TB NVMe ×6 (est. $80) = +$480
  - **TOTAL: $6,969.88 (floor)**
  - **Alternative — 6× K8 Plus 8845HS barebone @ $399.99 = $2,399.94** → +$290 vs K12 for the better 8845HS CPU (verify OCuLink first).

## DB Staleness Alert

`dealsdesk.price_reference` entries for K12/DDR5/MN56 were last updated **Aug 8, 2026** — **40+ days stale** as of Sep 16. DealsDesk needs to refresh these records via live browser capture (gmktec.com, firebatpc.com, newegg.com). `price_check.py` does not reliably cover mini PCs.

## Buying Windows & Recommendations

1. **K12 barebone @ $359.99 = BUY NOW.** Banner 6+ weeks, K11 precedent (+39% in 4 days), increase likely within 14 days.
2. **64GB SODIMM = HOLD.** Floor stable, no relief signal. Budget $650-730 per kit.
3. **FIREBAT MN56 = DEAD.** Remove from all planning. Site 404 confirms discontinuation.
4. **EVO-X1 pivot** remains recommended when DDR5 SODIMM cost is the blocker. Verify stock before trigger (Add to Cart disabled).
5. **DB refresh needed** — price_reference entries for mini PCs 40+ days stale.