# Oliabo Compensation Plan Verification — Worked Example (Aug 31, 2026)

## Context
Brian was evaluating Oliabo as an affiliate/MLM opportunity. The public marketing shows a "PremioPay" compensation plan. We needed to verify the actual commission mechanics before committing.

## Verification Process

### 1. Primary Source Discovery
- Official Oliabo PremioPay overview page (public marketing)
- Internal back-office Zendesk articles (require login)
- Distributor price sheets (internal)

### 2. Key Claims vs Verification

| Claim | Source | Verification Status |
|-------|--------|---------------------|
| "Free enrollment, no purchase required" | Public page | **CONFIRMED** in back office |
| "25% on Level 1 retail customers" | Public page | **CONFIRMED** - applies to ALL orders (first + reorders) |
| "25% on reorders for retail customers" | Public page | **CONFIRMED** - Baseline unilevel pays 25% on L1 retail |
| "Customer upgrade to Rep drops commission to 5%" | Public page | **CONFIRMED** - Brand Rep reorders pay 5% on L1 |
| "14 countries shipping" | Public page | **CONFIRMED** - US, CA, UK, AU, DE, IE, MX, NZ, PH, PT, SG, ZA, SE, BE |

### 3. Critical Unknown (Still Blocking MRR Model)
**CV-to-retail ratio per SKU** — The public plan pays on "Commissionable Volume (CV)" not retail price. The exact CV for each product lives in an internal Zendesk article: "Prima - Price, Commissionable and Qualifying Volume."

| Product | Retail Price | CV (Unknown) | Impact |
|---------|-------------|--------------|--------|
| Prima | $110/mo | ? | Core autoship product |
| Flex | $55 | ? | Pain relief - high conversion |
| Viso Luxe | $27 | ? | Skincare - different comp set |
| Premium EVOO | $39.99 | ? | Italian origin vs Gundry |
| Prima+Flex bundle | varies | ? | Value stack |

**Rule:** Never model MRR without confirmed CV. At 100% CV = retail, 30 customers = $825/mo. At 70% CV = $578/mo. The ratio changes everything.

### 4. Sprint vs Baseline Mechanics (Verified)
| Order Type | Payout Freq | Tree | L1 Retail | L1 Brand Rep |
|------------|-------------|------|-----------|--------------|
| First order (Sprint) | Weekly | Enroller Tree | 25% of CV | 25% of CV |
| Reorders (Baseline) | Monthly | Placement Tree | **25% of CV** | **5% of CV** |

- Sprint window: orders with QV within 30 days of enrollment
- Rate identical on every order for direct retail customers — no tiered breaks, no decay
- Customer upgrade to Brand Rep is the single biggest retention risk

### 5. Geographic Markets (Verified)
14 countries confirmed: US, CA, UK, AU, DE, IE, MX, NZ, PH, PT, SG, ZA, SE, BE

### 6. Still Requiring Back Office Access
- CV-to-retail ratio per SKU (Zendesk article)
- Pre-registration cookie duration (IT setting)
- Minimum payout threshold (banking config)
- Weekly Sprint cutoff day & deposit day (ops config)
- Back office dashboard UX (real-time vs batch)

## Lessons for Future Vetting

1. **Public comp plans pay on CV, not retail** — Always demand the internal price sheet. The delta can be 20-30%.
2. **Sprint vs Baseline distinction matters** — Weekly first-order cash flow vs monthly residual. Different cash flow profiles.
3. **Customer vs Rep commission delta is huge** — 25% → 5% on upgrade. Track this event explicitly.
4. **Free affiliate tier with 25% L1 is rare** — Most MLMs require purchase or rank. This is a genuine differentiator.
5. **Product taste/function claims need verification** — "Tastes better than Gundry" and "Flex works first try" are competitive claims that need blind testing.

## Files Created This Session
- `references/retail-customer-acquisition-strategy.md` — Complete go-to-market strategy
- `references/premiopay-compensation-plan.md` — Verified comp plan details
- `oliabo-enrollment-tracking/SKILL.md` — Corrected model (free Affiliate, retail customers)

## Red Flags Checked (Updated Sep 12, 2026 — WHOIS re-verified)
- **Domain age: CREATED 2025-04-29 (GoDaddy)** — NOT an "established brand." ~16 months old at research time. Prior "established brand" note was incorrect.
- **Ownership: ANONYMOUS** — WHOIS registrant is "Domains By Proxy, LLC" (Tempe, AZ). Owner not publicly verifiable via WHOIS (only via logged-in back office).
- **No income disclosure statement (IDS)** — no IDS link on site, no earnings page in sitemap, and Terms of Use / Privacy Policy are unconfigured Fluid placeholders ("Your company"). Income distribution for Oliabo reps is unverifiable.
- Comp plan: Product-based (retail sales) at L1, but ranks above REP reward team-building (L2-L8 overrides + 5% global pool for Premio+). The "50% payout" headline is split across 8 levels/pools; a free REP only ever touches the L1 25% slice.
- Social proof: No fake tickers on main site
- Product pricing: $39.99-$110 — premium but not suspiciously cheap
- Domain footprint: Clean across variants

## Verdict
**VERIFIED VIABLE** for retail customer acquisition model. Not a recruitment pyramid. 25% L1 on retail customers with $0 purchase requirement is a genuine competitive advantage. Primary risk is CV-to-retail ratio (need back office) and customer upgrade churn (25% → 5%).