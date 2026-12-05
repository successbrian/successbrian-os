# Infra Ranker Post-Run Audit Findings — Aug 29 2026

## Corrected Schema & Extraction Patterns

### infra_rankings table
- PK: `listing_id` (NOT `id`)
- Timestamp: `ranked_at` (NOT `created_at`)

### marketplace_listings eBay Item ID Extraction
The documented `split_part(url,'/',7)` is **incorrect** for current URL formats.

**Robust extraction (handles both source_id formats):**
```sql
COALESCE(NULLIF(split_part(source_id,'|',2),''), source_id) as ebay_item_id
```

Formats observed:
- `v1|206515204033|0` → pipe-delimited, item ID at position 2
- `326840301412` → raw item ID (no pipes)

### Working Dedup Query
```sql
WITH buy_listings AS (
  SELECT r.listing_id, r.score, r.est_total_cost, 
         m.url, m.price as asking_price, m.source_id, m.title
  FROM public.infra_rankings r
  JOIN public.marketplace_listings m ON m.id = r.listing_id
  WHERE r.recommendation = 'BUY' 
    AND r.ranked_at >= NOW() - INTERVAL '1 hour'
),
deduped AS (
  SELECT COALESCE(NULLIF(split_part(source_id,'|',2),''), source_id) as ebay_item_id, *
  FROM buy_listings
)
SELECT ebay_item_id, COUNT(*) as rank_count, ...
FROM deduped GROUP BY ebay_item_id ORDER BY rank_count DESC;
```

## Audit Results (Aug 29 06:32 run)
- **35 rankings saved** (13 BUY, 8 HOLD, 14 SKIP) from 143 listings
- **1 true duplicate**: eBay item `336593486266` → listings 792833 & 799308 (same HP Tesla T4, $435, score 83)
- **1 risk flag on BUY**: listing 800115 (RTX A2000 12GB used) → `{used_pull}` — previously deployed GPU risk
- **0 stale rows** — all rankings from current run
- All 12 unique BUY items target `P0 GPU Inference (vLLM)` workload

## Risk Flag Reference
| Flag | Meaning | Action |
|------|---------|--------|
| `used_pull` | GPU previously in production/mining/heavy inference | Verify condition, test before deploy |
| `mv_inflated` | Market value may be inflated | Cross-check sold comps manually |

## Post-Run Checklist (Add to Workflow)
1. Run dedup query above after every ranker execution
2. Flag any BUY rows with `array_length(risk_flags,1) > 0`
3. Verify `stale_rows = 0` (confirms full refresh)
4. Report unique BUY count (not raw row count) to Brian