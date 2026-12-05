---
name: affiliate-jv-bonus-strategy
description: Use when planning Brian's affiliate JV bonus strategy.
category: revenue
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Affiliate JV Bonus Strategy — Owned-Audience Growth Engine

## When to use
Any time Brian is thinking about building his email list, growing social/YouTube/blog audience, partnering with affiliates, or creating a "juicy" AI product for others to distribute as a bonus. This is his primary audience-acquisition strategy, not a one-off campaign.

## The core model
The JV bonus is the distribution engine; the permission-based email list is the business asset.

```
Affiliate's buying list
  → Brian's opt-in page (affiliate gets conversion lift, no fulfillment)
    → tagged, permission-based email list (Brian owns the relationship)
      → nurture via email / social / blog / YouTube
        → AI training → Hermes Agent setup → hardware/VPS/software affiliate offers
          → Brian's own SaaS / courses / services
```

The durable advantage is the owned list, not any single affiliate relationship. Affiliates change; the list compounds.

## The three-tier bonus ladder
Same core IP, increasing depth and exclusivity at each tier. Weight must match where it sits in the funnel.

1. **Free lead magnet** — thin, useful slice (e.g. 20 AI Follow-Up Swipes). Top of funnel. Requires double opt-in. Builds list + discovers partners.
2. **FE bonus** — complete implementation pack (prompt library + SOP + templates + walkthrough). Makes the front-end offer easier to say yes to. Requires email + receipt.
3. **OTO bonus — crown jewel** — the reason a buyer takes the upsell (e.g. "AI Employee: 24/7 Closer"). Requires email + receipt/purchase identifier.

Rule: a "20 prompts" PDF is a lead magnet, not an OTO bonus. Do not under-build — the bonus must feel worth MORE than the upsell it attaches to.

## Capture rules (non-negotiables)
- The unlock form is Brian's form, never the affiliate's form. If the affiliate hosts it, the play is dead.
- Free assets: double opt-in.
- Paid FE/OTO assets: require email + receipt number, order ID, or agreed postback before delivery.
- Never buy or import purchased email lists — a bought name is worth 10x less than an opted-in name and wrecks sender reputation.
- Tag every lead by partner, campaign, audience, and buyer intent.
- Make the bonus exclusive or time-bounded so the affiliate has a real conversion asset.

## Audience segmentation — never conflate
Different audiences need different freebies AND different partners:

- **Network marketers / MLM distributors** → "AI for network marketers" (recruiting DMs, follow-up, objections). This is the gold audience and Brian's 34-year moat.
- **Tech / AI / hardware buyers** → Hermes Agent setup guides, local AI hardware buying guides (RAM-first). High-ticket, separate partner set.
- **Local business owners** → lead follow-up, appointment setting, quote sequences.

Do not send a network-marketer list a mini-PC email unless they've self-identified as technical. Segment on interest captured at opt-in.

## What the affiliate gets (the real deal)
The affiliate only cares about one thing: does this make THEIR offer convert better. Give them:
- Exclusive/time-bounded bonus with ready-made promo copy, posts, banners, bonus-page
- Zero fulfillment burden (self-serve delivery)
- Optional backend revenue share or negotiated commission
- A unique asset their buyers can't find elsewhere

## Partner qualification
Prioritize a smaller list of PROVEN BUYERS over a large cold list. Score 1–5 on: buyer intent/past purchases, audience fit, list quality/engagement, trust, willingness to use unique tracking + receipt verification. Red flags: purchased/scraped lists, no buyer evidence, vendor refuses clear terms, high refunds/non-payment complaints, affiliate wants to host the form and withhold leads.

## Compliance distinctions
- **Network marketing EDUCATION (skills: recruiting, follow-up, objections, AI tools)** — safe, evergreen, attracts distributors.
- **Opportunity hype (income claims, "join my team", autoship promises)** — gets channels demonetized/flagged. Teach skill, never promise results.
- **Health/wellness (Oliabo, Zilara)** — separate compliance risk. Do not blend medical claims with recruiting content; keep as its own pillar.

## Flagship product positioning
Frame the product as an EMPLOYEE, not a course or PDF: "hiring a 24/7 AI that does the job" converts better than "another AI training course." Sell a working system (prompts + SOP + templates + setup walkthrough + video), never a PLR-style repack. Differentiation = Brian's real multi-agent experience, translated for non-technical buyers.

## Channel / blog mapping
- One YouTube channel: network marketing education + AI (top of funnel).
- One blog to start, not several — it holds SEO long-tail and captures email; split into niche blogs only after seeing what ranks.
- Separate health/wellness pillar inside the same channel, not blended with recruiting content.
- Hardware/VPS/software affiliate offers are downstream of a warm list, not the entry offer.

## Workspace mapping
Live strategy + product docs live in the AnythingLLM workspace `ai-affiliate_jv-bonus_giveaway` (workspace id 19): charter, AI Employee product spec, JV partner model, capture/delivery flow, content blueprint, pilot checklist. Update there for session detail.

## Pitfalls
- Answer the exact question asked. If Brian asks whether a slug is a good *workspace name*, do not editorialize about the *product name* — he corrected this explicitly ("i didn't ask you if it's a good product name").
- Don't literally buy lists. The whole point is building an opted-in list the same size but worth 10x.
- Don't lead with Hermes/technical guides for MLM lists — lead with prompts/SOP; save technical guides for the tech crowd.
- Don't conflate lead-magnet economics with paid-bonus economics — free magnets get volume/low-intent; paid FE/OTO bonuses get fewer but proven buyers (the OTO bonus captures the highest-intent buyer in the room).
- Don't make income claims. Compliance kills MLM content faster than any competitor.
