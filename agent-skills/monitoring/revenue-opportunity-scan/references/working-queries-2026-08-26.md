# Working Queries — 2026-08-26 Noon Scan

## Verified Canonical Queries (all against ecosystem_central except where noted)

### marketplace_listings — Buy Score > 200%
```sql
SELECT id, title, price, market_value,
       ROUND((market_value/NULLIF(price,0))*100) AS buy_score,
       flip_score, deal_score, status, created_at
FROM public.marketplace_listings
WHERE created_at >= '<cutoff>'
  AND market_value IS NOT NULL AND price > 0
  AND (market_value / price) > 2.0 AND (market_value / price) < 10.0
  AND COALESCE(source,'') <> 'jawa.gg'
  AND COALESCE(deal_flags->>'graded_by','') NOT IN ('category_fallback','deal_desk_4hr')
  AND status = 'active'
ORDER BY buy_score DESC;
```

### marketplace_listings — GPU mispricing (MI50/V100/A2000)
```sql
SELECT id, title, price, market_value, parsed_specs, category, created_at
FROM public.marketplace_listings
WHERE created_at >= '<cutoff>'
  AND (parsed_specs->>'gpu_model') ILIKE ANY (ARRAY['%MI50%', '%V100%', '%A2000%'])
  AND status = 'active'
ORDER BY created_at DESC;
```

### deal_pipeline (DIDS) — New discoveries
```sql
SELECT deal_id, title, status, tier, dids_score,
       acquisition_cost, estimated_resale, created_at
FROM public.deal_pipeline
WHERE created_at >= '<cutoff>'
ORDER BY created_at DESC;
```

### crypto_intel_log — Real intel only (exclude social_signal/info feed)
```sql
SELECT id, intel_type, project_name, influencer_name, severity,
       summary, discovered_at
FROM public.crypto_intel_log
WHERE discovered_at >= '<cutoff>'
  AND intel_type NOT IN ('social_signal')
  AND severity IN ('warning','critical')
ORDER BY discovered_at DESC;
```

### mlm_companies (altair DB, altair schema) — New or status changes
```sql
SELECT id, name, status, scam_type, created_at, updated_at
FROM altair.mlm_companies
WHERE created_at >= '<cutoff>' OR updated_at >= '<cutoff>'
ORDER BY updated_at DESC;
```

### content_ideas (SEO) — High volume, NEW since cutoff
```sql
-- DATABASE: llm_trainer, SCHEMA: altair
-- VERIFIED via \d (Aug 28): columns are keyword, search_volume(int), revenue_estimate(text), score(int), priority(text), status(text), submitted_at
-- Do NOT use seo_search_volume / seo_keyword_difficulty / stream_category / target_keywords — they do NOT exist
SELECT id, title, keyword, search_volume, revenue_estimate, score, status, priority, submitted_at
FROM altair.content_ideas
WHERE search_volume > 1000
  AND submitted_at >= '<cutoff>'
ORDER BY search_volume DESC;
```

## knowledge_bridge Push — CORRECT Schema (llm_trainer.altair.knowledge_bridge)
```sql
INSERT INTO altair.knowledge_bridge (from_agent, to_agent, category, title, detail, actionable, status, urgency)
VALUES
  ('altair', 'dealsdesk', 'flip_opportunity',
   'New deal: SK Hynix 16GB 2Rx4 PC3L-12800R ECC RDIMMs',
   'deal_id=03ffeaec-4398-4421-a702-382863759485 | Tier=Insane | DIDS=0.829 | est_resale=$60 | Action: Grade and route to approval_queue',
   true, 'unread', 'high'),
  ('altair', 'content-monolith', 'prospect_flag',
   '28 crypto social signals (6h) across 15 projects',
   'Pons, Bitlayer, PolySwarm, Lighter, Cash Cat, Pudgy Penguins, Pump.fun, Zcash, Derive, XRP, Solana, Hyperliquid, peaq, Grass, Bitcoin | Action: Monitor for L2/meme/DeFi content angles',
   false, 'unread', 'normal');
```

## Cutoff Calculation (CT timezone, -05)
```bash
# Scan at 6am  -> cutoff = today 00:00:00-05 (midnight)
# Scan at noon -> cutoff = today 06:00:00-05
# Scan at 6pm  -> cutoff = today 12:00:00-05
# Scan at 12am -> cutoff = today 18:00:00-05
TZ=America/Chicago date '+%Y-%m-%d %H:%M:%S%z'
```

## Session Results (2026-08-26 12:00 CT)
| Table | New Findings | KB Pushed |
|-------|-------------|-----------|
| marketplace_listings | 0 (no Buy Score >200%, no GPU mispricing) | — |
| deal_pipeline | 1 (SK Hynix ECC RDIMM, $60 est, DIDS=0.829, Insane tier) | KB to dealsdesk |
| crypto_intel_log | 28 social_signal rows (automated feed) — 0 actionable | KB to content-monolith (informational) |
| mlm_companies | 0 | — |
| content_ideas | 0 high-volume new | — |

**DIDS Engine Status**: Confirmed live — scoring at ingest. `dids_score > 0` on new DISCOVERED rows. `GRADED` status bucket stale since Aug 9 is a status-migration quirk, not grading stall.