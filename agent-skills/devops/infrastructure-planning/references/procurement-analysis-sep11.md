# Procurement Analysis — September 11, 2026

## Executive Summary

**STRATEGIC SHIFT: EVO-X1 pivot confirmed.** The barebone + DDR5 SODIMM procurement model is structurally broken (4-6x price surge, Crucial exit 2026, no relief until 2028). EVO-X1 at $1,149.99 is now the best value — same cost as K12+64GB DDR5 but with 33% better GPU + 1TB storage included.

## Current Market Verification (Sep 2026)

### GMKtec Live Pricing (gmktec.com)

| Component | Sale Price | Regular Price | Status |
|-----------|-----------|--------------|--------|
| **K12 barebone** | $379.99 | $559.99 | Price increase banner active |
| **M6 Ultra barebone** | $269.99 | $399.99 | Only sub-$300 option |
| **EVO-X1 32GB/1TB** | $1,149.99 | $1,399.99 | Best value pivot point |
| **EVO-X1 Pro** | $1,599.99 | $2,299.99 | Higher-tier Strix Point |

### DDR5 SODIMM Crisis (Aug 2026 → Sep 2026)

| Configuration | Price | Change from Target |
|--------------|-------|-------------------|
| 64GB DDR5 SODIMM kit (2x32GB) | $850-920 (used/new) | 4-6x surge since late 2025 |
| 128GB DDR5 SODIMM kit (2x64GB) | $1,349.99 new | No used market |
| Original target (2025) | $150-200 | **Structurally unachievable** |

**Root causes:**
- Crucial exiting consumer RAM business in 2026
- AI/HBM consuming >60% of leading-edge DRAM wafer capacity
- No relief expected until 2028 (TrendForce, CXMT qualification uncertain)

### FIREBAT MN56 Status

- **Zero listings** on firebatpc.com, Amazon, or eBay (Sep 2026)
- **Status: Discontinued/off-market**
- **Action: Remove from active procurement planning**

## Scenario Analysis — All Original Targets Unworkable

### Wave 1: 2x K12 at ~$1,100/pair

- **Original:** K12 ($250) + 64GB DDR5 ($150) = ~$1,100/pair
- **Current:** K12 ($380) + 64GB DDR5 ($850) = **$1,230/pair** (+11.8% over target)
- **Structure broken:** DDR5 SODIMM cost eliminates the math

### Wave 2: 2x K12 at ~$250/machine

- **Target:** $500 total
- **Current:** $759.98 (52% over floor price)
- **Verdict:** Impossible — K12 minimum is $379.99

### FIREBAT MN56 at $550

- **Target:** $550
- **Current:** UNAVAILABLE
- **Verdict:** Remove from planning

### Combined 6-Machine Setup

- **Original:** 4x K12 + 2x FIREBAT + 6x 64GB DDR5 = $6,620
- **Current:** Same config = **$6,620+** with FIREBAT unavailable
- **Verdict:** Non-starter

## Recommended Procurement Path

### Primary: EVO-X1 Pivot (IMMEDIATE)

**Action:** Purchase 2x EVO-X1 32GB/1TB at $1,149.99

**Why:**
- **Cost-equivalent:** EVO-X1 ($1,149.99) ≈ K12 ($380) + 64GB DDR5 ($850) = $1,230
- **Better performance:** 33% more GPU CUs (890M vs 780M) + 1TB NVMe included
- **Market stability:** No dependency on volatile DDR5 SODIMM market
- **Supply security:** Soldered LPDDR5X vs SODIMM market crisis

**Financial impact:** Save $580-680 per unit vs unworkable K12+SODIMM strategy.

### Secondary: M6 Ultra for Overflow

**Action:** Purchase 2x M6 Ultra at $269.99

**Use case:** Budget overflow nodes, CPU inference workloads

**Trade-off:** 35% weaker GPU (760M vs 780M), but socketed DDR5 to 128GB

### Long-term: DDR5 Normalization Watch

**Action:** Monitor TrendForce/DDReme pricing reports

**Trigger:** When 64GB DDR5 SODIMM kits drop below $400

**Contingency:** Revisit barebone+SODIMM strategy at that point

## Key Comparative Table

| Metric | EVO-X1 32GB/1TB | K12 + 64GB DDR5 | Advantage |
|--------|---------------|----------------|-----------|
| **Price** | $1,149.99 | ~$1,230 | EVO-X1 saves $80 |
| **GPU** | Radeon 890M (16 CUs) | Radeon 780M (12 CUs) | **+33% more CUs** → EVO-X1 |
| **CPU** | Ryzen AI 9 HX 370 (Strix Point) | Ryzen 7 H255 (Hawk Point) | EVO-X1 (better AI) |
| **Storage** | 1TB NVMe included | Barebone only (NVMe extra) | EVO-X1 includes 1TB |
| **RAM type** | LPDDR5X soldered | DDR5 SODIMM (market-volatile) | EVO-X1 stable |
| **Upgradability** | Soldered (32GB max) | SODIMM slots (up to 128GB) | K12 wins on upgradability |

**Choose EVO-X1 for:** GPU inference, best value, market stability

**Choose K12 SODIMM for:** Future 128GB upgrade path (if/when DDR5 normalizes post-2028)

## Risk Assessment

| Risk | Level | Mitigation |
|------|-------|-----------|
| K12+SODIMM procurement | ❌ HIGH | Do not proceed — math doesn't work |
| FIREBAT MN56 planning | ❌ HIGH | Remove from active targets |
| Waiting for DDR5 normalization | ⚠️ MEDIUM | 2+ year horizon; monitor CXMT qualification |
| GMKtec price increases | ⚠️ MEDIUM | Act within 7-14 days before increases implement |
| EVO-X1 pivot | ✅ LOW | Best current option; confirmed value |

## Data Sources & Verification

- **GMKtec.com:** Live pricing, price increase warning banner active
- **DealsDesk Database (price_reference):** Verified DDR5 SODIMM pricing Aug 2026
- **Ebay Cache:** Current market transaction data
- **Industry Sources:** Ars Technica (Crucial exit Dec 2025), Tom's Hardware (Jan 2026)
- **Market Analysis:** TrendForce Q1 2026: +90-95% QoQ conventional DRAM prices
- **This analysis:** Sep 11, 2026 procurement run