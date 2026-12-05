# Pricing Workflow — Mandatory Pattern

## The Rule
**Never present a price without checking `dealsdesk.price_reference` first.** If the database has a price with a source tag, use it. If not, say so and ask Brian or Gemini.

## Query Order
1. `SELECT * FROM dealsdesk.price_reference WHERE component_name ILIKE '%<term>%' ORDER BY fetched_at DESC` — check DB first
2. If found with source='Gemini Pro' AND fetched_at within 7 days → present as "Gemini: $X"
3. If found with source='Brian Lathe' or 'Core 4 Solutions' → present as "Local supplier: $X"
4. If found with source='eBay' → present as "eBay: $X"
5. If NOT found → say "Not in database — needs pricing" and offer to query Gemini

## Source Attribution (MANDATORY)
Every price presented MUST include:
- Dollar amount
- Source (Gemini Pro, Core 4 Solutions, eBay, Brian Lathe, etc.)
- Date fetched

Never: "$512GB NVMe is $25"  
Always: "Gemini Pro (Aug 1): 512GB NVMe Gen3 ≈ $22.50"

## Cross-Reference Gemini Against Itself
Gemini gives different prices on different days. When a new Gemini price conflicts with an existing Gemini price:
1. Flag it in verification_chain
2. Present both to Brian
3. Let him decide which to trust

## Test Data Purge
If a price looks suspiciously low (NVMe at $18, SSD at $10) with no source date — it's probably test data DealsDesk left behind. Delete it immediately and tell Brian.

## Price Quality Badges
When presenting flip prices, always include:
- SOLD(14) — backed by 14 actual eBay sales
- ASK(23) — 23 active listings, asking prices only  
- est — Gemini estimate, not verified
- NEEDS GEMINI — no pricing at all

## Never Guess
If the database has no price and you can't reach Gemini — say "I don't have verified pricing for this. Want me to queue it for Gemini?" Never pull a number from memory or training data.
