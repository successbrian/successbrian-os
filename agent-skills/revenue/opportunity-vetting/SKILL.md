---
name: opportunity-vetting
description: Vet MLM/business opportunities before investing.
tags: [due-diligence, mlm, network-marketing, red-flags, whois]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Opportunity Vetting — Due Diligence Before Investing or Building

## When to use
Brian is considering investing in, promoting, or building around any third-party opportunity:
- MLM / network-marketing companies (GottaHaveTraffic, Le-Vel, Neumi, etc.)
- Local service businesses (emergency services, home repairs, etc.)
- Franchise or business opportunities
- Investment propositions

Vet it BEFORE he commits money or brand equity. Answer the direct question
("is this opportunity viable?") with evidence, not vibes.

## Local Service Business Vetting Framework
When evaluating local service opportunities (like emergency water heater replacement, HVAC, plumbing, etc.):

### 1. Service Gap Analysis
- Identify the primary service provider(s) in the vertical (e.g., Home Depot for home services)
- Determine their typical service radius (e.g., 20-30 miles same-day, 40 miles emergency)
- Map areas beyond this radius using GIS/drive-time analysis
- Focus on "true gaps" (>40-50 miles) where corporate coverage is limited

### 2. Market Signal Assessment
- **Housing Stock**: Target areas with >30% housing built before [relevant lifespan] (e.g., pre-2000 for 10+yr water heaters)
- **Population Trends**: Look for >1.5% annual growth in micropolitan areas
- **Climate Factors**: Consider how local climate affects failure rates (thermal cycling, etc.)
- **Income Levels**: Median household income sufficient for emergency service affordability
- **Seasonality**: Understand demand fluctuations (e.g., WH failures peak in winter)

### 3. Competitive Landscape
- **Local Providers**: Count licensed contractors per 10k population (<15 indicates opportunity)
- **Big Box Competition**: Note presence of alternatives (Lowe's typically 1:3 ratio with primary provider)
- **Specialists**: Check for dedicated service companies in the area
- **Service Area**: How far competitors travel for emergency jobs
- **Response Times**: Average emergency response time in hours
- **Pricing Tiers**: Budget/mid/premium positioning

### 4. Financial Modeling
- **Addressable Market**: Estimate total addressable jobs/year in the zone
- **Capture Rate**: Realistic percentage you expect to capture (start conservative: 8-12%)
- **Job Value**: Average revenue per job (parts + labor) - use local market data
- **Commission Structure**: Understand local plumber payout models:
  • Flat fee: $100-$350 per completed installation
  • Percentage: 8%-12% of total invoice
  • Average ticket: $1,800-$4,500+ (higher for tankless conversions)
- **Cost Structure**: COGS, labor, overhead, marketing, vehicle, insurance, licensing
- **Scenarios**: Run conservative, moderate, aggressive projections
- **Key Metrics**: Monthly profit, ROI %, payback period

### 5. Validation Steps (Before Building)
- **Distance Verification**: Use Google Maps for actual drive-times (not straight-line)
- **Market Data**: Pull Census/American Community Survey data for target ZIPs
- **Competition Scan**: Search Google Business for service providers in target areas
- **Lead Test**: Run small targeted ad campaign ($20-100) to test cost-per-lead
- **Supply Check**: Verify wholesale pricing availability from local distributors
- **Commission Validation**: Confirm payout structures with local plumbers before finalizing model

### Technique: Data-First Approach
When search tools are limited or unreliable:
- Use primary sources: whois, direct API calls, government data portals
- Build local databases to store verified information (PostgreSQL + Python interface) - see the water heater opportunity analysis system as a concrete example
- Create validation scripts to check schema and data integrity
- Use simple verification approaches rather than complex automated systems initially

### MLM Compensation Plan Analysis
For MLM/network marketing opportunities:
- **Obtain the official compensation plan**: Look for PDF documents on the company's website (typically at `/compensation-plan.pdf`, `/earn/compensation.pdf`, or similar paths)
- **Key elements to extract**:
  - Matrix structure details (width x depth, commission percentages per level)
  - Binary/Team structure qualifications and payout rules
  - Volume requirements for different income streams
  - Compression/flushing policies
  - Qualification thresholds (Personal Volume requirements)
  - Additional income streams (matching bonuses, leadership bonuses, etc.)
- **Verification techniques**:
  - Check if income comes primarily from product sales vs recruitment
  - Verify volume requirements are tied to actual product purchases
  - Look for compression protection (earnings pass up when upline isn't qualified)
  - Confirm volume never flushes while account is active
  - Validate that commissions are calculable with simple math (as stated in Zilara's plan: "Every payout can be verified by anyone with a calculator")

## Crypto MLM/Arbitrage Platform Verification
For opportunities claiming yields from crypto arbitrage, AI trading, or similar mechanisms (especially those with MLM components):

### 1. Environment Isolation (Critical First Step)
- **Create a brand new wallet** (fresh MetaMask/Truffle Wallet with no prior platform interaction)
- **Create a brand new email** (ProtonMail/Tutanota with no ties to your identity)
- **Fund with minimal amount** from an exchange (e.g., 10-20 USDT)
- **Never use referral links** from the person inviting you—use direct URLs only
- *Why?* Prevents contamination from referral tracking and ensures blind testing

### 2. Passive Yield Accumulation Test (Phase 1)
- **Deposit the minimum allowed amount** (e.g., 10 USDT)
- **Do NOT interact with the platform for 72 hours**:
  - Do not log in
  - Do not check balances
  - Do not click any buttons
  - Do not open Telegram/Discord links
- **After 72 hours, log in and check balance**:
  - If balance increased *without any action*: suggests passive yield crediting
  - If balance stayed flat/decreased OR requires clicking to see earnings: **yield is breakage-dependent** (not genuine arbitrage)
- *Why?* Tests whether the claimed mechanism works passively—as advertised—or requires user activity (a red flag for breakage mechanisms)

### 3. Daily-Click Requirement Test (Phase 2)
- **If Phase 1 shows yield accrual without clicks**: proceed to test click requirement
- **Reset balance to minimum** (withdraw/re-deposit if needed, keeping isolation)
- **For 5 consecutive days**:
  - Days 1-4: Log in once daily at same time, click "Daily Reward" immediately on login
  - Day 5: Log in at same time but **DO NOT CLICK** the daily reward button
  - Wait 24 hours, then check balance
- **Compare Day 4 vs. Day 5 earnings**:
  - If Days 1-4 show consistent yield but Day 5 shows $0: **click is mandatory** (breakage mechanism confirmed)
  - If Day 5 shows yield despite no click: click requirement not enforced
  - If Days 1-4 show inconsistent/no yield: system may be broken or fake
- *Why?* Directly tests the breakage mechanism that inflates promised yields through forfeited rewards

### 4. Withdrawal Reliability Test (Phase 3 - Ultimate Test)
- **After Phase 2**, withdraw the smallest possible amount (e.g., 5 USDT) to your new wallet
- **Note exact time of withdrawal request**
- **Wait 72 hours** (platform's max stated processing time)
- **Check external wallet** for arrival:
  - **PASS**: Funds arrive within 72h, amount = requested − 3% fee (e.g., 5 USDT → 4.85 USDT)
  - **FAIL**: 
    - Funds do not arrive within 72h
    - Amount received < expected (extra hidden fees)
    - Account frozen/locked or demands additional action (e.g., "refer 3 people to withdraw")
    - Silent failure or error message
- *Why?* Tests the only promise that matters: "Your capital isn't locked." If withdrawals fail, the entire premise collapses.

### 5. Referral & Compensation Reality Check
- **Ask the inviter for proof of their own withdrawals**:
  - Screenshot showing funds leaving the platform and arriving in their external wallet
  - Transaction hash verifiable on-chain explorer
- **Calculate their actual net yield**:
  - (Total withdrawn − Total deposited) / (Days × Average balance) × 100%
  - Should be far below advertised rates if sustainable
- **Inquire about recruitment commissions**:
  - What percentage do they earn on your deposit?
  - Is their income primarily from referrals vs. claimed mechanism?
- *Why?* In crypto MLM schemes, the real profit engine is often recruitment—not the advertised mechanism. If the inviter can't show verifiable, withdrawable profits from the mechanism itself, the yield is likely funded by new deposits.

### 6. On-Chain/Technical Verification (If Applicable)
- **If platform claims token-based rewards**:
  - Check blockchain explorer for actual token transfers matching claimed earnings
  - Look for bot-like trade patterns if arbitrage is claimed (e.g., rapid YES/NO swaps on Polymarket)
- **If platform claims exchange integration**:
  - Verify API keys/status with the claimed exchange (if possible)
  - Check for actual trade logs matching platform statements
- *Why?* Many schemes fake dashboard earnings with no underlying activity. On-chain proof is hard to falsify.

### Outcome Interpretation
- **All Phases PASS** (rare): Base yield crediting works, clicks enforced, withdrawals reliable → still treat as high-risk; verify with larger test over longer period
- **Phase 1 FAIL** (no yield without clicks): Yield is activity-gated breakage—**"AI arbitrage" is likely a front for an engagement trap**
- **Phase 3 FAIL** (withdrawal blocked/delayed/fees): **Cannot trust platform with funds**—treat balance as unrecoverable
- **Any inconsistency**: System unreliable or deceptive—do not deposit more

### Critical Mindset
- Treat any funds placed in such platforms as **100% at-risk speculative capital**, not an investment
- The advertised yield is almost always funded by **new deposits** (Ponzi dynamics) and **breakage** (forfeited rewards)
- Your recruitment effort—not the mechanism—is likely the real profit source for the inviter
- Only proceed with amounts you can afford to lose completely; never invest based on promised yields alone
- **Low yields are deceptive**: Even if the platform shows 0.1% daily yield, this is often illusory due to:
  - **Withdrawal risk**: Verified cases of permanent fund locks (e.g., 20,000 USDT refusal) mean your "earnings" may be phantom dashboard numbers
  - **Breakage tax**: Daily-click requirements, 20% protocol fees (on profits), and 3% withdrawal fees erode any tiny yield; to net 0.1% daily requires ~0.18% gross yield, which exceeds realistic arbitrage yields (≤0.05% net/day after fees)
  - **Opportunity cost**: That capital could be earning verifiable yield elsewhere (e.g., 3-5% on Aave USDC lending) with lower risk and transparent mechanics
  - **Time & attention tax**: Daily-click requirements consume minutes daily for yield that may not exist
  - **Social capital risk**: Recruiting others (as often encouraged) risks damaging trust if the scheme collapses
- **Risk-adjusted return is negative**: Modeling shows expected value deeply negative due to high probability of total loss versus small, uncertain gains
- **True productivity requires verification**: Only consider capital productive when you can verify the yield source (e.g., on-chain lending audits) and control the risk; never trust dashboard numbers alone

#### Specific Implementation Pattern from Water Heater Opportunity Analysis:
1. **Database Schema Design**: Create tables for opportunity zones, market signals, competitive landscape, and financial projections with clear separation between contractor financials and lead generator revenue model
2. **Appointment-Based Modeling**: Target specific daily appointment goals (e.g., 1-2 appointments/day) and calculate annual capacity based on working days and conversion rates
3. **Commission Structure Integration**: Incorporate specific payout models (flat fee vs percentage) with tiered service types (standard vs tankless)
4. **Validation Workflow**: 
   - Schema verification scripts
   - Ad-hoc verification of component integration
   - Sample data validation against expected calculations
   - Cross-checking of derived metrics (revenue, profit, ROI, payback)
5. **Iterative Refinement**: Start with conservative estimates, then test assumptions through small validation campaigns before full deployment

## Red-flag checklist (in priority order)
1. **Domain age.** `whois <domain>.com | grep -iE "Creation Date"`. A domain under ~6 months old = no track record. GottaHaveTraffic was 2 weeks old when vetted.
2. **Anonymous ownership.** `whois <domain>.com | grep -iE "Registrant|Organization"`. "Domains By Proxy" / "Registration Private" = owner is hiding. Cross-check: does the alleged owner's name appear ANYWHERE in the site HTML? If not, the owner is unverifiable — say so, don't paper over it.
3. **Recruitment-focused comp plan.** curl the site and grep for "matrix", "referral", "100% of your matrix", "even people you didn't sponsor". If income comes from recruiting rather than product sales, it's a pyramid shape with a product costume.
4. **Fake social proof.** "recent paid member" scrolling tickers, "N new members" counters = manufactured urgency/herd proof.
5. **Suspiciously cheap product.** e.g. "250 targeted clicks for $25" = $0.10/click. Real targeted traffic runs $0.50–$3+/click. Cheap = bot/pop-under/autosurf garbage.
6. **Sloppy domain footprint.** Check .com / .net / .org variants. Unrelated MLM content on a variant (e.g. .org serving an Aquafeel "finance your dream car" page) = throwaway.

## Technique: go direct when search is down
Search backends on this box are frequently captcha-blocked (SearXNG → Qwant/Startpage). For due diligence, skip web_search and hit primary sources:
- `whois <domain>.com` — domain age + registrant (the single most revealing signal).
- `curl -sL <domain> | sed 's/<[^>]*>/ /g' | grep -iE "matrix|referral|compensation|earn|founder|owner|ceo"` — comp plan + ownership hints.
- `curl -s -o /dev/null -w "%{http_code}" https://<sub>.domain/` — subdomain/country variants.

## Honesty rule (non-negotiable)
Always separate VERIFIED from UNVERIFIED. Never present "couldn't find evidence against" as "legit." A brand-new anonymous matrix with a $0.10/click product is HIGH RISK even without a proven fraud — report it that way, then let Brian decide.

## Deliverable shape
- Direct answer up front (legit / unverifiable / high-risk).
- Evidence list (red flags found).
- What you could NOT check (broken search, anonymous whois) — stated plainly.
- A recommendation that protects his brand equity, not just the sunk $.

## Red-flag checklist (in priority order)
1. **Domain age.** `whois <domain>.com | grep -iE "Creation Date"`. A domain under
   ~6 months old = no track record. GottaHaveTraffic was 2 weeks old when vetted.
2. **Anonymous ownership.** `whois <domain>.com | grep -iE "Registrant|Organization"`.
   "Domains By Proxy" / "Registration Private" = owner is hiding. Cross-check: does the
   alleged owner's name appear ANYWHERE in the site HTML? If not, the owner is
   unverifiable — say so, don't paper over it.
3. **Recruitment-focused comp plan.** curl the site and grep for "matrix", "referral",
   "100% of your matrix", "even people you didn't sponsor". If income comes from
   recruiting rather than product sales, it's a pyramid shape with a product costume.
4. **Fake social proof.** "recent paid member" scrolling tickers, "N new members"
   counters = manufactured urgency/herd proof.
5. **Suspiciously cheap product.** e.g. "250 targeted clicks for $25" = $0.10/click.
   Real targeted traffic runs $0.50–$3+/click. Cheap = bot/pop-under/autosurf garbage.
6. **Sloppy domain footprint.** Check .com / .net / .org variants. Unrelated MLM content
   on a variant (e.g. .org serving an Aquafeel "finance your dream car" page) = throwaway.

## Technique: go direct when search is down
Search backends on this box are frequently captcha-blocked (SearXNG → Qwant/Startpage).
For due diligence, skip web_search and hit primary sources:
- `whois <domain>.com` — domain age + registrant (the single most revealing signal).
- `curl -sL <domain> | sed 's/<[^>]*>/ /g' | grep -iE "matrix|referral|compensation|earn|founder|owner|ceo"` — comp plan + ownership hints.
- `curl -s -o /dev/null -w "%{http_code}" https://<sub>.domain/` — subdomain/country variants.

## Honesty rule (non-negotiable)
Always separate VERIFIED from UNVERIFIED. Never present "couldn't find evidence against"
as "legit." A brand-new anonymous matrix with a $0.10/click product is HIGH RISK even
without a proven fraud — report it that way, then let Brian decide.

## Deliverable shape
- Direct answer up front (legit / unverifiable / high-risk).
- Evidence list (red flags found).
- What you could NOT check (broken search, anonymous whois) — stated plainly.
- A recommendation that protects his brand equity, not just the sunk $.

## Support Files

| File | Purpose |
|------|---------|
| `references/water-heater-opportunity-system.md` | Complete water heater emergency replacement market analysis with GIS data, financial modeling, and validation workflow |
| `references/gottahavetraffic-vet-example.md` | Worked example: GHT vetted HIGH RISK — 2-week domain, anonymous whois, matrix comp, fake ticker, $0.10/click product |
| `references/appointment-based-modeling.md` | Appointment-based financial modeling for local service businesses (daily appointment goals, capacity, conversion) |
| `references/oliabo-comp-plan-verification.md` | Worked example: Oliabo PremioPay verified VIABLE — 25% L1 retail customer, free affiliate, product-based, CV-to-retail ratio unknown |
| `references/zilara-comp-plan-analysis.md` | Detailed analysis of Zilara's 2x15 matrix compensation plan with binary backend, including structure, qualification requirements, and verification points |