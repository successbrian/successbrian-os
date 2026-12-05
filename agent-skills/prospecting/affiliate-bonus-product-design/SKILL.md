---
name: affiliate-bonus-product-design
description: Design premium JV bonuses for FE and OTO offers.
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Affiliate Bonus Product Design

## When to use

Use this skill when designing an AI product, bonus, lead magnet, or AnythingLLM knowledge base intended to make an affiliate offer more attractive—especially when the goal is to capture buyer leads through a front-end (FE) or one-time offer (OTO) bonus.

## Core model

Do not confuse these two models:

1. **JV brokerage** — connect a vendor and an affiliate, negotiate terms, and take a small override. This needs an owned audience or large deal volume.
2. **Bonus-provider/list-leverage model** — create a valuable asset that an affiliate wants to attach to an existing offer. The affiliate supplies distribution; the bonus provider captures the buyer's opt-in and builds the relationship.

For this ecosystem, the bonus-provider model is usually the better first move because it creates owned leads rather than a thin brokerage commission.

## Product principle: sell a machine, not a PDF

A premium bonus should feel like a working system, not a thin information product. A strong product includes:

- a concrete buyer outcome
- prompts, SOPs, templates, or workflows
- a short walkthrough or implementation guide
- a clear reason it improves the affiliate's conversion or OTO take rate
- self-serve delivery with no fulfillment burden for the affiliate

The product must be difficult to replace with a cheap PLR bundle. If it is only a list of generic prompts, position it as a free lead magnet—not as the crown-jewel OTO bonus.

## Funnel weights

Use one product family with three levels of depth:

- **Lead magnet:** a thin, useful slice that attracts a broad list.
- **FE bonus:** a complete system that makes the affiliate's front-end offer more valuable.
- **OTO bonus:** the highest-value version, designed to be worth more than the upsell itself.

The OTO bonus should target proven buyers. It can require an email and purchase receipt to unlock, making it a high-intent lead-capture asset rather than a generic free download.

## Naming and AnythingLLM workspaces

Separate the product identity from the distribution context:

- **Product name:** buyer-facing value, such as "AI Employee."
- **Workspace slug:** concise product or knowledge-domain identity, such as `ai-employee`.
- **Campaign slug:** optional context such as `ai-employee-jv-bonus`.

Prefer lowercase, hyphen-separated slugs. Avoid underscores, internal filing language, and words such as `giveaway` when the product is meant to feel premium. If the user explicitly supplies a slug, create that exact slug; if asked to compare names, recommend the stronger product-facing name without silently renaming the artifact.

After creating a workspace, verify the exact `slug` and display `name` in the live AnythingLLM SQLite database. A `200` response containing HTML is not proof that the workspace was created.

## Affiliate value proposition

The affiliate gets a bonus that makes their offer easier to sell, improves perceived value, and requires no fulfillment work. Possible compensation structures include:

- revenue share on the downstream offer
- a freebie swap
- exclusive access for their buyers
- co-branded delivery with clear attribution

Do not ask an affiliate to hand over a list for vague exposure. The offer must create measurable conversion value or a fair exchange.

## Lead capture

Use the bonus provider's own registration page. The standard unlock mechanic is:

> Enter your email and purchase receipt number to unlock the bonus.

Use double opt-in where appropriate. Never treat purchased email lists as equivalent to JV-acquired leads; JV leads are opted in and therefore more valuable.

## Audience matching

Match the asset to the affiliate's audience:

- Network marketers: AI follow-up, objection handling, recruiting, content repurposing, and practical agent workflows.
- AI/technical buyers: working agent setups, local hardware guidance, automation templates, and implementation walkthroughs.
- Hardware buyers: local AI hardware buyer's guide, build recipes, compatibility checks, and deployment SOPs.

Do not give a technical Hermes guide to a non-technical MLM list when a simple prompt/SOP package will convert better.

## Validation checklist

Before pitching the product to affiliates, verify:

1. It visibly improves the affiliate's offer or OTO conversion.
2. Delivery is self-serve and creates no support burden.
3. It cannot be trivially replaced by a generic PLR product.
4. The registration page captures the buyer's email and purchase proof.
5. The product name communicates value rather than internal campaign mechanics.
6. The affiliate has a real incentive to promote it.

## References

- `references/jv-bonus-product-design.md` — observed workflow, naming decision, capture mechanics, and AnythingLLM verification pattern.
