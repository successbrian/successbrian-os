# DDR5 Pricing Reality Check — July 2026 (Updated with Task 4 Memflation Intelligence)

## Critical Discrepancy Found

The infrastructure-planning SKILL.md states:
- "32GB kit: $320-480. 48GB kit: $500-600. 64GB kit: $820-1,300."
- "No relief until 2028. Current pricing is new baseline."

But current market data (July 2026) shows significantly lower pricing for **DDR5-4800/5600 ECC UDIMM**:

| Capacity | Current (Jul 2026) | Projected Q3 2026 |
|----------|-------------------|-------------------|
| 16GB     | $85               | —                 |
| 32GB     | $165              | $130              |
| 64GB     | —                 | $250              |

**Key distinction:** The SKILL.md prices appear to reflect **DDR5 ECC RDIMM (server)** or bundled kit pricing, while the above reflects **DDR5 ECC UDIMM (workstation/consumer)** pricing — different market segments.

## Implications for K11 Fleet

- **K11-Alpha (Xeon E5-2650 v2):** DDR3 platform — cannot accept DDR4 or DDR5. Task premise "migrate from DDR4 to DDR5" is invalid for this CPU generation.
- **R730/R740XD (DDR4 platforms):** Can use DDR4 ECC RDIMM. DDR5 requires next-gen (R750/R760, SPR/EMR).
- **Strix Halo/Point mini PCs (EVO-X2, M6 Ultra, F5A):** Use LPDDR5X (soldered) or socketed DDR5 SODIMM — different form factor, not UDIMM/RDIMM.

## Procurement Guidance

1. **Never quote DDR5 prices without specifying form factor:** UDIMM vs SODIMM vs RDIMM vs LPDDR5X
2. **Server DDR5 (RDIMM) remains expensive** — 64GB RDIMM ~$800-1,200
3. **Workstation DDR5 (UDIMM) is affordable** — 32GB UDIMM ~$130-165
4. **Mini PC DDR5 (SODIMM/LPDDR5X)** — buy integrated systems (EVO-X2 at $3,499.99 with 128GB included)
5. **Memflation applies to server RDIMM primarily** — AI/HPC demand drives RDIMM pricing

---

## 2026 DDR5 SODIMM Pricing (NEW — Jul 26, 2026)

### 64GB DDR5 SODIMM (2x32GB) — Current Pricing

| Tier | Price Range | Notes |
|------|-------------|-------|
| Standard Non-ECC DDR5-5600 | $700-$1,150 | Crucial, PNY, Silicon Power, Corsair, Kingston, OWC |
| Discounted/Open-box | $240-$600 | Occasional deals, limited availability |
| Specialized ECC Workstation | Up to $2,000 | OWC ECC SODIMM, server-grade |

**Historical context:** Late 2025 pricing was $160-$250 for 64GB DDR5 SODIMM kits. The 2026 surge is a 3-4× increase driven by AI/HBM demand.

### Form Factor Distinction (CRITICAL)

| Form Factor | Typical Use | 64GB Price Range |
|-------------|-------------|------------------|
| DDR5 ECC RDIMM (server) | EPYC 9004, Xeon Scalable | $820-$1,300 |
| DDR5 ECC UDIMM (workstation) | Desktop platforms | $250 (projected Q3) |
| DDR5 SODIMM (laptop/mini PC) | K11, K12, EVO-X1 | $700-$1,150 |
| LPDDR5X (soldered) | EVO-X2, M900 | Included in system price |

**Never quote DDR5 pricing without specifying form factor.** The 3-4× spread between RDIMM and SODIMM is significant.

### Impact on K11/K12 Build Cost

| Component | Old Estimate | 2026 Reality |
|-----------|-------------|--------------|
| 64GB DDR5 SODIMM | $140-$300 | **$700-$1,150** |
| K11 fully built (with 64GB RAM) | ~$620-$764 | **~$1,234-$1,684** |
| EVO-X1 (32GB/1TB) | N/A | **$1,149.99** — now cheaper than K11 with 64GB |

### Key Takeaway

The 2026 DDR5 SODIMM surge makes the EVO-X1 at $1,149.99 (with 32GB LPDDR5X included) the most cost-effective inference node for the ecosystem. Building a K11 with 64GB DDR5 RAM now costs $1,234-$1,684 — $85-$535 more than the EVO-X1.

---

## Task 4 Memflation Intelligence (July 18, 2026) — NEW MARKET DATA

### Structural Price Explosion Already Underway (TrendForce / Counterpoint / Industry Sources)

- **Q1 2026**: DRAM contract prices surged **93–98% QoQ** (TrendForce, confirmed by Counterpoint Research)
- **Q2 2026 Forecast**: Additional **58–63% QoQ** increase projected
- **Consumer DDR5**: 32GB kit jumped from **$80–120 (mid-2025) → $300–500 (2026)** — 3-4× in <12 months
- **Server DDR5 (ECC RDIMM)**: **32GB DDR5-4800 ~$320–480**, **64GB ~$820–1,300** — **NOT** consumer $85/$165 pricing
- **Lenovo at ISC 2026**: Confirmed "RAM prices will not fall to 2025 levels"

### Root Cause: AI/HBM Structural Capacity Shift (Not Cyclical)

- Samsung, SK Hynix, Micron collectively redirected **>50–60% of DRAM wafer capacity to HBM3/HBM3E** for AI accelerators
- HBM uses **2.5×–3× more wafer area per bit** than DDR5 due to TSV stacking + advanced packaging
- **"Memflation" is permanent for this cycle**: AI demand growing faster than total DRAM bit output
- TrendForce: *"Selling DDR5 becomes more profitable than HBM from a margin perspective in 2026"* — but this is **margin optimization, not capacity expansion**

### No Meaningful Supply Relief Until 2028+

- New fab capacity (Samsung Taylor, Micron Idaho/Clay, SK Hynix Yongin) comes online **late 2027 – 2028 at earliest**
- By 2028, **AI training/inference demand will have grown 5–10×** (HBM4, larger clusters, agentic AI)
- **DDR4 EOL**: Micron/Samsung ending DDR4 production 2025–2026; DDR5-only roadmap
- **CXMT (China)** ramping DDR5 but **not qualified for server RDIMM** yet; consumer-only for now

### Ecosystem Reality Check (Live Data)

| Asset | Current State | Implication |
|-------|---------------|-------------|
| **K11-Alpha** | 192GB DDR4 (8×24GB) on DDR3 platform (E5-2650 v2) | EOL tech; DDR4 supply drying up; cannot expand |
| **train_altair_brain** | RETIRED Jul 12 (freed ~17GB RAM) | Marginal relief; DDR3 platform dead-end |
| **EVO-X2** | $3,499.99 w/ 128GB DDR5 (consumer LPDDR5X) | Not server-grade; no ECC; not scalable |
| **M6 Ultra** | $399 + DDR5 up to 128GB (SODIMM) | Client platform; irrelevant for EPYC 9004 |
| **Next Platform (Task 2)** | EPYC 9004 (12-channel DDR5-4800) | **Needs 384GB–1.5TB/node** for AI workloads |

---

### Procurement Timing Analysis — CRITICAL WINDOW

#### **Critical Window: Q3 2026 Contract Negotiations**
- Server OEMs (Dell, HPE, Lenovo, Supermicro) lock **Q3–Q4 2026 contract pricing NOW**
- Spot market already **$320–480/32GB**, **$820–1,300/64GB** — contract prices will reset higher
- **Every quarter of delay = 50–60% price increase** (compounding)

#### **Target Configuration for EPYC 9004 (12-Channel DDR5-4800)**

| Capacity | Modules | Est. Cost (Q3 2026 Contract) | Est. Cost (Q1 2027 Spot) |
|----------|---------|------------------------------|---------------------------|
| 384GB (12×32GB) | 32GB RDIMM | ~$15,000–19,000 | ~$25,000–30,000 |
| 768GB (12×64GB) | 64GB RDIMM | ~$35,000–45,000 | ~$60,000–75,000 |
| 1.5TB (12×128GB) | 128GB 3DS RDIMM | ~$90,000–120,000 | ~$150,000–200,000 |

**Recommendation**: Target **768GB/node minimum** (64GB×12) for training/inference headroom; budget **$40K–50K/node for memory alone**.

---

### Hedge Strategy

1. **Lock Q3 2026 server DDR5 contracts NOW** via distributors (CoreWave, ServerSupply, NEMIX, Kingston Enterprise)
2. **Qualify 2–3 suppliers** (Samsung, SK Hynix, Micron) — avoid single-source risk
3. **Pre-buy 32GB/64GB RDIMM inventory** for K11-Alpha bridge (DDR4 EOL; spot market drying up)
4. **Monitor CXMT DDR5 RDIMM qualification** (2026–2027) for cost-down tier
5. **Financial hedge**: Consider DRAM ETF (DRAM) or Micron/Samsung calls as portfolio offset

---

## Action Items

- [ ] Update infrastructure-planning SKILL.md DDR5 Reality section with form-factor clarification
- [ ] Add DDR5 form-factor decision matrix to references/
- [ ] Tag all future DDR5 price entries in hardware_price_history with form_factor column
- [ ] **NEW**: Create hardware_price_history table with form_factor column (see Task 2 DB gaps)
- [ ] **NEW**: Document Q3 2026 contract negotiation strategy in procurement playbook
- [ ] **NEW**: Track HBM capacity shift metrics as leading indicator for DDR5 pricing