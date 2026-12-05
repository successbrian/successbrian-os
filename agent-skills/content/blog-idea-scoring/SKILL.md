---
name: blog-idea-scoring
description: Rank blog ideas by traffic, affiliate, leads, and ecosystem.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Blog Idea Scoring

Use this skill whenever Brian asks to rank blog ideas, choose the next content topic, compare keyword candidates, or connect SBOS keyword research with the blog/content engine.

## Operating Principle

SBOS is the decision and orchestration layer; the blog/content engine remains the execution layer. SBOS selects and prioritizes ideas, records assumptions and decisions, and routes work. It does not replace content generation, rewriting, publishing, or the blog manager's editorial process.

Every ranking must distinguish:

- measured facts: current traffic, conversions, commissions, leads, keyword data, content status
- modeled estimates: month-6 traffic, expected sales, expected leads
- assumptions: CTR, ranking probability, conversion rate, lead qualification, retention
- confidence: high, medium, low, or unknown based on data completeness

Never present a proxy score as a real forecast. A score is a prioritization tool, not a promise of visitors or revenue.

## Required Output

For each idea, show:

1. rank
2. blog/idea name
3. estimated monthly unique visitors at month 6, with a range
4. estimated affiliate sales per month, with a range
5. estimated qualified leads per month, with a range
6. ecosystem leverage and the specific channels involved
7. execution cost and major risks
8. confidence level
9. the top reasons for the rank and the top reasons it could fail

If data is missing, use an explicit assumption and mark the estimate low confidence. Do not invent a precise number.

## Canonical Identity and Data Boundaries

Use `public.blog_ideas` as the canonical content identity for blog ideas. Use `public.keyword_inventory` as shared keyword infrastructure. Do not use `successbrian_os.blog_state` architecture goals as blog ideas; it is a separate orchestration entity and can pollute rankings.

Keep the three data flows connected:

```text
keyword research
  -> blog_ideas / blog_ideas identity
  -> blog_keywords and content plans
  -> SBOS scoring and decisions
  -> blog_manager execution
  -> analytics and actual outcomes
  -> score calibration
```

The durable sync must preserve the identity of each blog idea and keyword. Never create a new blog merely to represent a keyword cluster that already belongs to an existing blog.

## Scoring Model

Use a 0-100 component score and a weighted composite. The default starting weights are:

- Traffic potential: 35%
- Affiliate sales potential: 25%
- Qualified lead potential: 20%
- Ecosystem leverage: 15%
- Execution cost/risk: 5% penalty or adjustment

Do not hard-code these weights forever. Adjust them when Brian gives a new strategic priority, but record the change in the scoring metadata.

### 1. Traffic Potential

Prefer a bottom-up forecast:

```text
month-6 monthly visitors =
  attainable search volume
  x attainable CTR
  x ranking probability
  x content coverage factor
```

Use keyword volume, search intent, competition, authority gap, content maturity, and historical ranking performance where available. Raw `opportunity_score` is only a relative keyword signal; it is not a visitor forecast.

For each keyword, estimate a range rather than a single point when the data is sparse. Aggregate at the blog-idea level without double-counting overlapping keywords.

### 2. Affiliate Sales Potential

Use expected-value economics:

```text
affiliate sales =
  visitors
  x affiliate click-through rate
  x landing-page conversion rate
  x commission value
  x repeat/retention factor
  x payout quality factor
```

Distinguish cash commission, store credit, retail margin, recurring commission, and non-monetary value. Do not treat a competitor's monthly subscription cost as proof of market size. It is at most a weak market-size proxy and must be labeled as such.

For Brian's ecosystem, account for MoreMito-style store credit separately from cash payouts because store credit can create a different retention and funnel dynamic.

### 3. Qualified Lead Potential

Use:

```text
qualified leads =
  visitors
  x lead-capture rate
  x qualification rate
  x deliverability/engagement factor
```

A lead is not merely a form fill. Count only leads that match the intended audience and can enter a real follow-up path. Where available, use Oliabo capture, Systeme.io contacts, newsletter subscribers, event attendance, and reply/engagement signals.

### 4. Ecosystem Leverage

Score concrete cross-channel value, not generic "ecosystem fit":

- Oliabo lead capture and follow-up
- Lyra newsletter distribution and research repurposing
- MoreMito store credit and recurring funnel value
- Cross-blog authority and internal linking
- Video, short-form, social, and podcast reuse
- DealsDesk pricing/inventory data where relevant
- AnythingLLM/Second Brain reuse
- Existing audience and distribution channels
- Compute or production cost
- Keyword cannibalization across blogs

Revenue is ecosystem-level. Do not assign revenue ownership to a single blog agent or blog.

### 5. Execution Cost and Risk

Include:

- research and writing effort
- hosting/compute cost
- reviewer burden
- legal/compliance risk
- affiliate-program risk
- keyword competition
- brand/entity ambiguity
- duplicate-topic or cannibalization risk
- dependence on a blocked source or single vendor

Use this as a transparent adjustment or penalty, not as a hidden score.

## Workflow

1. **Consult first.** Read the Second Brain, current SBOS goals/backlog, relevant blog schema, and live data. Do not answer from memory when fresh data exists.
2. **Confirm scope.** Identify the canonical blog ideas, current content plans, affiliate programs, keyword sources, and actual analytics.
3. **Normalize identity.** Map keywords to the correct `blog_idea_id`; remove architecture-goal noise from `blog_state`.
4. **Collect evidence.** Prefer live analytics and campaign data over assumptions. Label every unavailable field.
5. **Build ranges.** Create low/base/high traffic, affiliate, and lead estimates. Use explicit assumptions and confidence.
6. **Calculate components.** Apply the model above and store the factor breakdown as structured data or JSON metadata.
7. **Rank.** Sort by composite score, but preserve component scores and the reason for each position.
8. **Review candidates.** Check duplicates, cannibalization, affiliate fit, audience fit, and production readiness.
9. **Persist.** Write structured scoring results to SBOS/Second Brain; do not create a research memo in the home directory.
10. **Write back.** Record what was learned, assumptions, and any decision needed from Brian.

## Verification

Before reporting a ranking:

- verify every candidate blog idea has exactly one score row
- verify all component scores are within 0-100
- verify rank order matches composite order
- verify no architecture-goal rows are mixed into content rankings
- verify duplicate keywords and overlapping ideas are handled
- verify affiliate and lead estimates are labeled as modeled
- verify missing data produces low confidence rather than false precision
- run the scoring engine again after keyword, plan, or analytics changes
- inspect the final dashboard/view and the underlying rows

## Pitfalls

- Do not equate `keyword_inventory` volume with traffic.
- Do not use a raw opportunity score as a month-6 visitor forecast.
- Do not let all ideas receive maximum scores because a denominator is too small; calibrate against observed ranges or a documented benchmark.
- Do not treat monthly competitor cost as market size without evidence.
- Do not treat a competitor lead yield as a guaranteed lead count.
- Do not hide assumptions inside a single composite number.
- Do not rank by revenue alone and thereby optimize blogging for revenue; use traffic, audience, authority, and ecosystem value too.
- Do not create duplicate blogs for the same brand, topic, or affiliate program.
- Do not let SBOS micromanage editorial production; keep selection and execution separate.
- Do not report a first-pass score as a verified forecast.

## Support Files

- `references/blog-idea-ranking-session-2026-09-20.md` — session-specific data boundaries, observed limitations, and the first-pass model from the SBOS/blog integration work. Recompute before using any values there.

## Ecosystem Leverage — Weighted Sub-Factors

When scoring ecosystem leverage, weight these concrete factors by their actual downstream value:

| Sub-factor | Why it matters | How to score |
|------------|---------------|--------------|
| Oliabo lead capture | Direct revenue path; captured leads enter MLM funnel | 0-30 based on proven capture capacity |
| Lyra newsletter distribution | Research → brief → newsletter audience | 0-20 based on newsletter reach |
| MoreMito store credit | Unique monetization: recurring value, not one-time commission | 0-25 store-credit-specific bonus |
| Cross-blog authority | Internal links + shared audience boost | 0-15 based on blog cluster size |
| Video/social reuse | 70% asset reuse lowers production cost | 0-10 per repurposing path available |
| Compute/production cost | Direct cost per piece produced | Invert: lower cost = higher score |
| Keyword cannibalization | Multiple blogs competing for same SERP | Penalty: -10 to -20 per overlap |

**Important:** Revenue is ecosystem-level — do not assign revenue ownership to a single blog agent or blog. Score each idea by its contribution to the ecosystem, not its isolated revenue.
