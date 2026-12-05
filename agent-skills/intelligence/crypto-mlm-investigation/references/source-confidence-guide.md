---
guide: Source Confidence Weighting for Crypto Intelligence
version: 1.0
applies_to: All crypto yield, MLM, and arbitrage scheme investigations
---

# Source Confidence Guide

## Hierarchy (Highest to Lowest Confidence)

### 1. PRIMARY SOURCES — **CONFIRMED** when verified
- Official company documents, terms of service, whitepapers (direct observation)
- Blockchain explorers for token movements, contract interactions, balances
- Official government registrations (ASIC, Companies House, SEC EDGAR, etc.)
- Court documents, regulatory filings, official warnings
- Direct screenshots/video of platform in operation
- Bank/wallet transaction records (with consent)
- **Your own verification protocol results** (Phase 1-3 test outcomes)

### 2. REGULATORY/OFFICIAL — **LIKELY** when from authoritative body
- Official warnings from financial regulators (SEC, FCA, KNF, ASIC, MAS, etc.)
- Law enforcement statements or indictments
- Financial ombudsman rulings
- Police reports or official investigations

### 3. INDEPENDENT TECHNICAL ANALYSIS — **LIKELY** when reproducible
- Code audits from reputable firms (Quantstamp, Trail of Bits, OpenZeppelin, CertiK)
- Network traffic analysis showing actual behavior
- Smart contract audits (if token-based)
- Independent forensic accounting reports
- Mechanical feasibility calculations (latency, fees, capacity constraints)

### 4. OBSERVABLE BEHAVIOR — **PLAUSIBLE** when consistent
- Withdrawal processing times (tested with small amounts)
- Telegram/Discord group activity and admin behavior
- Website uptime and functionality
- Public social media posts from verified users
- Domain registration and hosting details (WHOIS, SSL certs)

### 5. SECONDARY SOURCES — **PLAUSIBLE** if corroborated, **UNVERIFIED** if solo
- News articles from reputable outlets (verify claims independently)
- Industry reports from neutral research firms
- Academic studies on similar schemes
- Whistleblower testimonies (corroborate when possible)

### 6. BIASED SOURCES — **LOWEST CONFIDENCE** for factual claims, **CONTEXT ONLY**

| Source Type | Bias Direction | Confidence for Facts | Use For |
|-------------|----------------|----------------------|---------|
| **Watchdog sites** (behindmlm, investigations.org) | Negative — compete for same audience | **UNVERIFIED** for "Ponzi" labels; **PLAUSIBLE** for collected documents/timelines | Leads for verification, document collection |
| **Promoter/affiliate sites** | Positive — referral revenue | **UNVERIFIED** for earnings claims; **UNVERIFIED** for "guaranteed" yields | Context on marketing tactics |
| **Competitor attacks** | Negative — stealing downline | **UNVERIFIED** | Awareness of competitive landscape |
| **Paid/sponsored content** | Positive — paid placement | **UNVERIFIED** | Not reliable for any factual claim |
| **Anonymous forums** (Reddit, Bitcointalk) | Unknown | **UNVERIFIED** | Leads only, never conclusions |

## Special Handling Rules

### For Watchdog Sites (behindmlm.com, etc.):
1. **NEVER** cite their "Ponzi/scam" conclusion as fact
2. **DO** use their collected documents, screenshots, timelines as leads
3. **ALWAYS** verify each factual claim via primary/regulatory/technical sources
4. **NOTE** if they have affiliate links to "recommended alternatives" → competition motive
5. **STRENGTH**: Document collection and timeline building
6. **WEAKNESS**: Legal conclusions, motive attribution

### For Promoter Content:
1. Treat earnings claims as **advertising**, not financial projections
2. Look for: Actual product/service revenue vs. recruitment-focused income
3. Check: Stock photos, unverifiable identities in testimonials
4. Note timing: Early promoters may be genuine; later ones often replace exiting members

### For Regulatory Sources:
1. **VERIFY** the regulator actually issued the warning (check official website)
2. **DISTINGUISH**: Informal notices vs. formal enforcement actions
3. **CHECK**: Jurisdiction-specific vs. international coordination

## Confidence Labeling in Reports
Apply these labels to EVERY finding:

| Label | Definition | Action |
|-------|------------|--------|
| **CONFIRMED** | Multiple high-credibility sources OR direct verification | Base decisions on this |
| **LIKELY** | One high-credibility + corroborating medium | Treat as probable, verify if critical |
| **PLAUSIBLE** | Medium-credibility only, no contradictions | Monitor, don't decide on alone |
| **UNVERIFIED** | Single low-credibility OR contradictory | Flag as assumption, don't rely on |
| **DISPUTED** | High-credibility sources conflict | Investigate deeper, suspend judgment |

## Quick Reference: Confidence by Source Type

| Source | Max Confidence | Verification Needed |
|--------|----------------|---------------------|
| Your own $10 test result | CONFIRMED | None (you did it) |
| Blockchain explorer data | CONFIRMED | Cross-check multiple explorers |
| Government registry (ASIC, etc.) | CONFIRMED | Check current status |
| Regulator warning (official site) | LIKELY | Confirm on regulator's site |
| Technical audit (reputable firm) | LIKELY | Read audit, check scope |
| Platform's own FAQ/website | PLAUSIBLE | Test claims mechanically |
| Watchdog investigation | PLAUSIBLE (docs) / UNVERIFIED (conclusions) | Verify each fact independently |
| Promoter testimonial | UNVERIFIED | Treat as marketing |
| Anonymous forum post | UNVERIFIED | Lead only |

## Application in This Session
- **OxusTech mechanical max (≤0.05%/day)**: **CONFIRMED** — Gemini Pro technical analysis + Polymarket fee structure
- **OxusTech advertised yield (0.46-1.1%)**: **PLAUSIBLE** (website claim) → **CONFIRMED IMPOSSIBLE** via mechanical analysis
- **Withdrawal blocking (20k USDT)**: **LIKELY** — Gemini Pro intelligence (specific, dated complaint)
- **17-rank MLM structure**: **CONFIRMED** — Direct UI observation
- **Daily-click breakage**: **CONFIRMED** — Direct UI observation
- **Justin Hall as director**: **CONFIRMED** — ASIC registry
- **OneTrade → NeoBank reboot**: **LIKELY** — Gemini Pro intelligence (needs independent verification)
- **Capacity ~$14.9M/$15M**: **PLAUSIBLE** — Website claim, unverifiable
- **Gridinsoft/ScamAdviser flags**: **LIKELY** — Third-party services, verify independence

## Golden Rule
**When in doubt, lower the confidence label.** It's better to say "UNVERIFIED" and be wrong than "CONFIRMED" and be wrong. Overconfidence loses money and trust; underconfidence preserves both.