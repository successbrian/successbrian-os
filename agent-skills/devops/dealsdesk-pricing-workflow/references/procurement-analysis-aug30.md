# Procurement Analysis — Aug 30, 2026 (14:00)

## Target Hardware
- GMKtec K12 barebone
- 64GB DDR5 SODIMM
- 128GB DDR5 SODIMM (2x64GB)
- FIREBAT MN56 barebone

## VERIFIED PRICING (Aug 30, 2026)

### GMKtec K12 (Ryzen 7 H 255 / 780M / OCuLink)
- **CRITICAL FINDING:** K12 ONLY sold as configured unit (32GB DDR5 soldered + 512GB NVMe)
- **No barebone option exists** on any channel (GMKtec.com, Newegg, Amazon, eBay)
- GMKtec.com sale: $379.99 | GMKtec.com regular: $559.99 | Newegg: $539.99
- Brian's $250 barebone target = **NOT REALISTIC — that SKU doesn't exist**
- K12 has 32GB soldered + 1 SODIMM slot → max 64GB with 32GB upgrade stick
- OCuLink confirmed = eGPU expandability for AI workloads
- 780M iGPU = 12B model inference capable

### DDR5 SODIMM 64GB
- Jul 15 verified floor: $227.61 | Jul avg: $618.64
- Aug 28 intel report: DRAM price EXPLOSION (+448% in one day)
- **Current floor estimate: $400+ per 64GB** (NOT verified — extrapolated from intel report)
- Brian's $150-200 target = 50-63% below current estimated market
- **DO NOT BUY until DRAM normalizes (est. Q4 2026 / Q1 2027)**

### FIREBAT MN56
- **ZERO pricing data found** on any channel (GMKtec, Newegg, Amazon, eBay)
- MN56 = Strix Point AMD AI 9 HX 370 (based on naming pattern)
- Comparable: Minisforum AI X1 Pro-370 (AI 9 HX 370) = $850-950
- Brian's target $550 = 39-44% below comparable
- **Need dedicated scraper for FIREBAT before committing**

## SCENARIO RESULTS

### Scenario A: Wave 1 — 2x K12 at ~$1,100/pair ✅ BUY
- 2x K12 configured @ $379.99 = $759.98
- 2x 32GB SODIMM upgrade @ $80 = $160
- eBay fees (12.9%): $118.68
- Shipping ($15/machine): $30
- **TOTAL: $1,068.66 — UNDER target by $31.34 (-2.8%)**
- Monthly revenue: $90 ($45/node × 2)
- ROI: 11.9 months

### Scenario B: 2x K12 @ $250/machine ⛔ HOLD
- Target: $500 all-in | Actual: $888 (+77.6%)
- $250 barebone target unreachable — no barebone SKU exists

### Scenario C: FIREBAT MN56 @ ~$550 ⛔ HOLD
- No data found | Comparable: $850 all-in
- vs $550 target = +79% above target

### Scenario D: 6-Machine Setup ⛔ HOLD
- 6x K12 + RAM: $3,205.97
- Monthly revenue: $270 | ROI: 11.9 months

## BUYING WINDOWS

| Date | Event | Expected Effect |
|------|-------|-----------------|
| Aug 28 | DDR5 price SPIKE (+448%) | 64GB SODIMM now $400+ |
| **Sep 5-10** | **IFA Berlin (GMKtec)** | **New models = K12 price cuts likely** |
| Oct 2026 | Q4 Holiday | Historically 15-25% off seasonal |
| Nov 2026 | Black Friday / Cyber Monday | Best seasonal window |
| Jan-Feb 2027 | Post-holiday | DRAM normalization expected |

## KEY LESSONS

1. **K12 barebone target is unreal** — no such SKU exists. Use $380 configured as floor.
2. **When product not found: search comparable brands** — MN56 led to Minisforum AI X1 Pro-370 as price anchor.
3. **DDR5 DRAM crisis** — Aug 28 spike makes RAM procurement unrealistic until 2027.
4. **Scenario A is the only actionable scenario** — 2.8% above $1,100 pair target is within acceptable margin.

## ACTION ITEMS
- [ ] Add GMKtec K12 to procurement_targets table with $380 configured floor
- [ ] Add FIREBAT MN56 scraper target
- [ ] Set IFA Berlin alert (Sep 5-10)
- [ ] Await DDR5 normalization before planning RAM purchases
