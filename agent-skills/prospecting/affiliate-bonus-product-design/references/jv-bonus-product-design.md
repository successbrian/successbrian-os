# JV Bonus Product Design Reference

## Session-derived product decision

The strongest product identity is **AI Employee**, not an internal label describing the campaign. Recommended separation:

- Product: `AI Employee`
- Canonical AnythingLLM workspace: `ai-employee`
- Optional campaign context: `ai-employee-jv-bonus`
- Pitch: “Give your buyers an AI Employee as an exclusive FE/OTO bonus.”

A slug such as `ai-affiliate_jv-bonus_giveaway` is useful only as explicit user-selected campaign metadata. It is weaker as the canonical product workspace because it uses an underscore, exposes the internal distribution mechanic, and lowers perceived value with “giveaway.”

## Bonus-provider model

MunchEye is a discovery directory. It lists vendors and launches but does not perform trust vetting, audience matching, deal structuring, or relationship brokerage. The more valuable first model is to become the bonus provider:

1. Build a unique AI asset that improves an affiliate’s FE or OTO conversion.
2. Give the affiliate a self-serve bonus they can attach to their offer.
3. Deliver it through the bonus provider’s own registration page.
4. Capture the buyer’s email and purchase proof.
5. Nurture the captured buyer into the provider’s own products.

## Funnel weights

- Free lead magnet: thin slice, broad reach, low intent.
- FE bonus: complete system, fewer names, proven buyers.
- OTO bonus: crown jewel, fewest names, highest intent.

A “20 prompts” PDF belongs at the lead-magnet level. An OTO bonus needs a working system, SOPs, templates, and a walkthrough that feels more valuable than the upsell itself.

## Capture mechanic

Use the bonus provider’s form, not the affiliate’s hosted form.

> Enter your email and purchase receipt number to unlock the bonus.

Prefer double opt-in and preserve campaign/affiliate attribution.

## Product quality gate

Before approaching affiliates, confirm:

- The asset visibly improves their offer or OTO take rate.
- Delivery creates no fulfillment burden for them.
- It cannot be replaced by a generic PLR pack.
- The name communicates buyer value rather than internal mechanics.
- The affiliate receives a fair incentive, such as revenue share, exclusivity, a swap, or co-branded attribution.

## AnythingLLM verification pattern

When the API create endpoint returns HTTP 200 with an HTML SPA shell, creation did not occur. Use the live SQLite fallback and verify the exact row afterward.

- Live DB: `/home/successbrian/anything-llm/server/storage/anythingllm.db`
- Verify: `SELECT id, name, slug FROM workspaces WHERE slug='<exact-slug>';`

Never treat a `200` status alone as proof of creation.
