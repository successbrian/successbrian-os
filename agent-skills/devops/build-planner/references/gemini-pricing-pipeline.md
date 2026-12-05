# Gemini Pro Pricing Pipeline

## When to Use
When Brian asks "what does X cost?" and `price_reference` has no current entry for that component.

## Step 1: Gather unpriced components
Query the database for everything that needs pricing:
```sql
SELECT b.name, bi.component_name, bi.quantity
FROM public.build_items bi
JOIN public.builds b ON b.id = bi.build_id
WHERE bi.item_status = 'needed'
ORDER BY b.priority, bi.id;
```

## Step 2: Build the Gemini prompt
Group by component type. Be specific. Include:
- Component name, form factor, condition (used/working)
- Price per unit, not per lot
- Source type: BIN or sold_avg
- Confidence level
- "If you can't find a price, say so — don't guess."

Example format:
```
I need current US eBay pricing for server/homelab components. August 2026. Used/working condition.

MOTHERBOARDS
1. Z390 ATX board, 4 DDR4 slots, LGA1151 — basic model — used, working

Return as: component, price_per_unit, source_type (BIN or sold_avg), confidence.
```

## Step 3: Store in price_reference
When Brian pastes Gemini's response, insert each component:
```sql
INSERT INTO public.price_reference (category, component_name, specification, condition, avg_price, min_price, max_price, source, fetched_at)
VALUES ('MOTHERBOARD', 'Z390 ATX 4-DIMM LGA1151', 'Basic model, Used', 'used', 92.50, 85.00, 100.00, 'Gemini Pro', CURRENT_DATE);
```

## Step 4: Update build costs
After storing prices, recalculate `estimated_cost` for affected builds.

## Tracking Accuracy
Gemini Pro is an LLM — NOT a live pricing engine. Over time, compare Gemini prices against actual eBay sold comps:
- If Gemini says $50 and real sold is $45-55 → good
- If Gemini says $18 and real sold is $45 → bad — flag in notes
- The source tag lets us see which prices came from which source

## Pitfalls
- Gemini may hallucinate prices for obscure components
- Gemini prices can contradict previous Gemini prices — use the more recent, more specific entry
- Never present Gemini prices as "verified" — say "Gemini Pro estimate" or "unverified"
- Old Gemini data (pre-August 2026) in price_reference was likely test data — deleted
