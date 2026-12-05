---
name: mlm-competitive-intelligence
description: Research MLM competitors — features, comp plans, MLM check.
trigger: Use when evaluating MLM competitors or verifying platform MLM compliance.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.

# MLM Competitive Intelligence Research

## Overview

Systematic methodology for researching MLM competitors and their vendor ecosystems. Covers product features, compensation plans, pricing, positioning, technology integrations, affiliate programs, and — critically — **MLM-friendliness verification** of every platform in their stack.

## Research Workflow

### 1. Competitor Discovery & Profiling
- **Official site deep dive** — pricing page, features, FAQ, terms, AUP
- **Key figure identification** — founders, promoters, "co-designed by" credibility anchors
- **Target audience language** — note MLM-native terminology (duplication, power hours, genealogy, autoship, PV, check match)

### 2. Feature & Pricing Matrix
| Dimension | Capture |
|-----------|---------|
| Core product | What they actually sell (SaaS, leads, training, system) |
| Pricing tiers | Monthly/annual, feature gates, limits |
| Key features | Funnel pages, CRM, email, pipeline, team tools, training |
| Integrations | Email platforms, payment, MLM backoffices |
| Affiliate program | Commission %, recurring vs one-time, cookie life |

### 3. MLM-Friendliness Verification (CRITICAL)

**For every platform in competitor's stack (email, funnel, payment, CRM):**

1. **Read Acceptable Use Policy (AUP)** — search for: "multi-level marketing", "pyramid", "network marketing", "affiliate marketing", "business opportunity", "MLM"
2. **Read Terms of Service** — same keywords
3. **Check affiliate/partner program** — commission structure, restrictions
4. **Search public reputation** — "[Platform] MLM ban", "[Platform] terminated MLM account"

**Red flags = HARD BLOCK:**
- Explicit MLM/affiliate/network marketing prohibition
- Owner company known anti-MLM (ActiveCampaign, Mailchimp, etc.)
- "Business opportunity" content restrictions

**Green flags = ALLOWED:**
- No MLM mention in AUP/ToS
- Explicit MLM-friendly marketing
- Known MLM customer base (AWeber, GetResponse, Systeme.io)

### 4. Compensation Plan Analysis
For MLM competitors with comp plans (GHT, etc.):
- Map all components: fast start, matrix, check match, bonuses
- Calculate theoretical max payout % of revenue
- Identify sustainability risks (unlimited check match, matrix compression)
- Model member economics at different tiers

### 5. Positioning Synthesis
Produce:
- **Feature parity matrix** (us vs them)
- **Gap analysis** (what they lack that we can own)
- **Kill shots** (features they can't easily copy)
- **Marketing angles** (headlines, comparison frames)

## Tool Usage Patterns

| Task | Tools |
|------|-------|
| Official site scrape | `browser_navigate` + `browser_snapshot` (JS-rendered pricing) |
| AUP/ToS retrieval | `browser_navigate` to `/legal/aup`, `/legal/terms`, `/policies/acceptable-use` |
| Affiliate program check | `browser_navigate` to `/affiliate`, `/partners`, `/referral` |
| Web search for reputation | `web_search` with `"[Platform] MLM"`, `"[Platform] acceptable use policy"` |
| Comp plan calculator | Manual extraction + spreadsheet modeling |

## Pitfalls & Corrections

### ❌ DON'T assume MLM-friendliness from marketing
- Systeme.io markets to MLM but **verify AUP**
- SendGrid/Mailgun have no explicit ban but **require compliance** (opt-in, metrics thresholds)
- Postmark **owned by ActiveCampaign** → inherit anti-MLM stance

### ❌ DON'T trust affiliate program marketing pages alone
- Verify commission % on official page (Systeme.io = 60% lifetime, not 40%
- Check "lifetime recurring" vs "first payment only"
- Confirm cookie/attribution window
- **Verify the specific tier being referenced** — "200%" may be a position-match bonus on an expensive tier (e.g. GHT Quint at $125) or a first-order bonus, NOT the base commission on the $9.97 entry tier. Always ask: "200% of what? On which tier? Recurring or one-time?"

### ❌ DON'T skip matrix geometry validation
- GHT "Quint = 5 positions in 3x5 matrix" → geometry conflict (3 wide != 5 on L1)
- Always ask: where do extra positions actually sit?

### ❌ DON'T conflate commission structures across products
- **Got Backup: 200% first order ($19.94 one-time) + 25% recurring month 2+ ($2.49/mo)** — verified via Gemini 2026-08-31
- **GHT: 200% position match bonus on Quint ($125, 5 positions) and Single ($25, 1 position) tiers** — separate from GB
- **Oliabo: 25% ONE-TIME commission on first order only ($27.50 per signup)** — NOT lifetime, NOT MRR, NOT recurring. User correction 2026-08-31.
- The 200% number appears in BOTH Got Backup and GHT but for different reasons: GB has a first-order fast-start bonus, GHT has a position-match bonus on matrix tiers. Two different mechanics.
- **75% number** in product-intel docs refers to GB's TOTAL MLM POOL payout (CAB 25% + Cycle 37% + Generations 25% + Rank Pools 9% + Leadership 4% = 100%, of which 75% goes to affiliates). This is the binary structure payout, NOT the direct personal-referral commission.

### ❌ DON'T use cross-product assumptions to "rule out" claims
- INCORRECT reasoning pattern: "Product X has 200% on something, so Product Y obviously doesn't have 200%"
- Each product's comp plan is independent. A 200% mechanism in one tells you nothing about another.
- When verifying a commission claim, get the actual comp plan source — don't reason by exclusion from a different product's structure.

### ❌ DON'T cite your own intermediate analysis as a "verified source"
- A doc you wrote 10 minutes ago is not a "source" — it's an intermediate analysis
- True sources: official comp plan docs, product intel from Brian's own session notes, vendor official pages, third-party reviews
- Circular citations (doc A cites doc B which cites doc A) = garbage in, garbage out

### ❌ DON'T fabricate commission numbers when web search fails
- "Got Backup" → SearXNG returns Game of Thrones results (GOT acronym collision)
- When search returns irrelevant results, don't fill in numbers from other products' comp plans
- Fall back to: Brian's direct statements, in-repo product intel docs, vendor direct browser navigation, or asking Gemini/Claude with full context

### ✅ DO use live browser for JS-gated pricing
- SAGA pricing only visible via `browser_navigate` + interaction
- Static scrape misses tier limits (100/1K/unlimited emails)

### ✅ DO cross-reference with Brian's canonical knowledge
- Brian's direct statements override web evidence for internal IP
- Record in `dkis_brian_canonical` table for CDR module

## Output Artifacts

1. **Competitor Intelligence Doc** → AnythingLLM (ContactFlowCRM workspace)
   - Tagged: `competitor-<name>`, `competitive-intel`, `positioning`
2. **MLM-Friendliness Verdict** — Per platform, with AUP quotes
3. **Comp Plan Model** — Spreadsheet with payout % scenarios
4. **Positioning Matrix** — Feature parity + kill shots + angles

## References

- `references/saga-analysis-2026.md` — Full SAGA breakdown with live pricing
- `references/systemeio-affiliate-verification.md` — 60% lifetime confirmed
- `references/email-platform-mlm-audit.md` — SendGrid, Mailgun, Postmark, Amazon SES, AWeber, GetResponse
- `references/ght-comp-plan-model.md` — Single vs Quint, matrix geometry, payout %
- `references/cdr-module-design.md` — Contradiction Detection & Resolution for DKIS

## Related Skills

- `competitive-intelligence` (revenue) — general competitive analysis
- `deep-research-methodology` (devops) — multi-round research
- `domain-vetting` (devops) — platform verification
- `plan` (software-development) — mandatory AnythingLLM write-back