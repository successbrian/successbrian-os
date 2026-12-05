---
name: crypto-mlm-investigation
version: 1.0.0
description: Investigate crypto MLMs with mechanical feasibility checks.
trigger: Use when evaluating crypto yield programs or MLMs promising high returns.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Crypto MLM Investigation Methodology

## Purpose
Systematic framework for evaluating crypto yield programs, arbitrage schemes, and MLM structures to distinguish legitimate opportunities from fraudulent ones. Designed for Brian's ecosystem where capital preservation and reputation protection are paramount.

## Core Principles

### 1. Source Confidence Hierarchy
Weight every claim by source reliability:
- **CONFIRMED**: Direct observation, on-chain verification, multiple independent high-credibility sources
- **LIKELY**: One high-credibility source + corroborating medium-credibility sources
- **PLAUSIBLE**: Medium-credibility sources only, no contradictions
- **UNVERIFIED**: Single low-credibility source or contradictory reports
- **DISPUTED**: High-credibility sources conflict

**Watchdog sources (behindmlm, etc.)**: Treat "Ponzi" labels as allegations requiring independent verification. Use their document collection/timeline building, but verify facts elsewhere. Note if they have affiliate links to "recommended" alternatives.

### 2. Mechanical Feasibility First
Before evaluating marketing claims, test the **mechanical possibility**:
- What is the theoretical maximum yield from the claimed strategy?
- What are the latency, fee, and capacity constraints?
- Does the math work even under ideal conditions?

*Example*: Polymarket YES/NO arbitrage spreads typically net ≤0.05%/day after fees. A claim of 0.6-1.1%/day requires 12-22x daily turnover — **physically impossible** given 10-50ms windows and event resolution times.

### 3. Follow the Money Flow
Identify the **actual revenue source**:
- Legitimate: Protocol rewards, trading fees, lending interest, real service revenue
- Fraudulent: New deposits funding withdrawals (Ponzi), recruitment commissions (MLM), breakage from activity gates

### 4. Breakage Mechanism Audit
Catalog all mechanisms that reduce operator liability:
- Daily click/check-in requirements (forfeit yield for inactivity)
- Withdrawal fees, minimums, delays
- Protocol fees deducted from user profits
- Tiered yields requiring higher deposits
- "Recruit to vest" principal locks

Calculate: Does breakage cover the yield gap? Usually it covers <30% — the rest requires new deposits.

## Investigation Workflow

### Phase 1: Desk Research (30-60 min)
1. **Entity verification**: Legal registration, directors, jurisdiction (ASIC, Companies House, etc.)
2. **Website autopsy**: Claims vs. FAQ vs. compensation plan vs. ToS — document contradictions
3. **Social channel audit**: Telegram, YouTube, Discord — member counts, engagement quality, admin behavior
4. **Regulatory/checker flags**: Gridinsoft, ScamAdviser, Chainalysis, national regulator warnings
5. **Historical pattern matching**: Founder's prior schemes, reboot patterns (e.g., OneTrade → NeoBank)

### Phase 2: Mechanical Analysis (15-30 min)
1. **Yield source decomposition**: What exactly generates the return?
2. **Constraint mapping**: Latency windows, fee structures, capacity limits, settlement times
3. **Theoretical max calculation**: Best-case scenario math
4. **Gap analysis**: Advertised yield vs. mechanical max

### Phase 3: Verification Protocol (Low-cost, High-signal)
**Standard $10-20 Test** (run blind, no recruitment):
1. Fresh wallet + fresh email (no prior interaction)
2. Deposit minimum amount (e.g., 10 USDT)
3. **Wait 72h WITHOUT logging in, clicking, or referring**
4. Check balance:
   - PASS: ≥0.25% net increase without any action
   - FAIL: Balance unchanged/decreased OR requires click to see yield
5. Test withdrawal (if Phase 1 passes):
   - Withdraw minimum amount
   - PASS: Arrives within stated time minus only stated fee
   - FAIL: Delay, extra fees, lock, refusal

### Phase 4: Wallet/On-Chain Analysis
- Query balances, token holdings, transaction patterns via block explorer APIs
- Note: API access often blocked by Cloudflare — use browser or alternative endpoints
- Look for: Contract interactions, deposit/withdrawal patterns, related addresses

### Phase 5: Recruitment Structure Mapping
- Document compensation plan tiers, ranks, commission types
- Identify: Is income from product/service or recruitment?
- Calculate: Recruitment volume needed to sustain payouts

## Red Flag Checklist (Auto-fail if ≥3 present)
- [ ] Advertised yield > theoretical mechanical max
- [ ] Verified withdrawal blocking/refusal
- [ ] MLM structure with >3 ranks or recruitment-based commissions
- [ ] Daily activity gate (click/check-in) for yield accrual
- [ ] "Recruit to unlock/vest principal" mechanism
- [ ] Anonymous team / single nominee director
- [ ] Capacity claims near saturation with continued marketing
- [ ] Regulatory warnings from ≥2 independent sources
- [ ] Domain split (marketing vs. deposit infrastructure)
- [ ] "Risk-free" marketing contradicted by own FAQ

## Output Format
Produce a standardized report with:
1. Executive summary (1 paragraph)
2. Key findings table with confidence levels
3. Mechanical feasibility verdict
4. Verification protocol results (if run)
5. Red flag count and verdict
6. Recommended action (avoid / test with $X / monitor)
7. Sources consulted with confidence ratings

## References
- `references/oxustech-case-study.md` — Full OxusTech/OneTrade/NeoBank analysis (Sep 2026)
- `references/verification-protocol.md` — Detailed $10 test procedure
- `references/source-confidence-guide.md` — Expanded source weighting framework