# GPU SKU Substring-Matching Collision Bug (verified 2026-08-30)

## Symptom

Substring (`ILIKE '%<TOKEN>%'`) detection for enterprise/datacenter GPUs in
`marketplace_listings` (and `sourcing_price_history.sku`) returns large numbers of
UNRELATED products whose titles contain the same short token.

## Verified false-positive mapping (2026-08-30, ecosystem_central)

| Token | Intended | False-positive title examples |
|-------|----------|------------------------------|
| H100 | NVIDIA H100 80GB | Corsair iCUE H100i Elite Capellix (liquid cooler) |
| B200 | NVIDIA B200 96GB | Cisco UCS B200 M5 Blade Server |
| B300 | NVIDIA B300 288GB | (none yet — B300 collides with B300xx, B3000) |
| H200 | NVIDIA H200 141GB | Corsair H200i (liquid cooler line) |
| H500 | (future NVLink) | Fractal Design Core 500 cases, H500 PSUs |
| Xe3 | Intel Xe3P GPU | Dell OptiPlex XE3 Tower, Samsung xe303 Chromebook |
| Xe3P | Intel Xe3P GPU | (clean) |
| P4 | Tesla P4 8GB | P4 19V 4.74A power adapter, USB-C PD 100W P4 charger |
| Mi400 | AMD Instinct MI400 | (clean so far) |
| Mi450 | AMD Instinct MI450X | (clean so far) |

## Reproduction query

```sql
SELECT source, title, price
FROM marketplace_listings
WHERE (title ILIKE '%H100%' OR title ILIKE '%B200%' OR title ILIKE '%B300%'
       OR title ILIKE '%H200%' OR title ILIKE '%MI450%' OR title ILIKE '%MI400%'
       OR title ILIKE '%Crescent%' OR title ILIKE '%Xe3%')
  AND status = 'active'
ORDER BY price ASC
LIMIT 30;
```

On 2026-08-30 this returned 31 rows: 0 datacenter GPUs, all coolers/blades/desktops.

## Corrected patterns (use full-model + discriminators)

```sql
-- GOOD: manufacturer + VRAM + architecture context
WHERE (title ILIKE '%NVIDIA H100%' AND title ILIKE '%80GB%')
   OR (title ILIKE '%NVIDIA B300%' AND title ILIKE '%288GB%')
   OR (title ILIKE '%AMD Instinct MI400%')
   OR (title ILIKE '%AMD Instinct MI450X%')
   OR (title ILIKE '%NVIDIA RTX 6000 Ada%')
-- GOOD: composite key approach
   OR (source = 'ebay' AND title ~* 'rtx\s*6000' AND title ILIKE '%48GB%')
```

Do NOT use bare `%H100%`, `%B200%`, `%Xe3%`, `%P4%` — they collide.

## Rule of thumb

- Tokens >= 4 chars + discriminators (manufacturer/VRAM) = safe.
- Tokens < 4 chars or ambiguous (H100, B200, Xe3, P4, X1, Z1) = ALWAYS require brand/CPU-family prefix.
- When in doubt, whitelist known model designations instead of substring-matching.

## Impact on enterprise GPU tracking

The substring collision makes H100/H200/B200/B300, MI350/MI400/MI450, and Crescent Island
(GPU Xe3P) effectively invisible in marketplace_listings deal detection — real enterprise
GPU listings are buried under cooler/blade/desktop noise.

## Where this was found

- The bug was surfaced by DealsDesk midnight intel run (2026-08-30 00:24)
- Affects: crescent-island intel queries, MI450X/B300 intel files, all GPU deal queries
- The grading pipeline itself (deal_grader.py, enhanced_deal_grader.py) is clean — bug is in queries
