# Working Queries — Midnight Scan (Aug 30 00:06 CT)

Connection: `psql -h /var/run/postgresql -U successbrian -d ecosystem_central`
All queries verified against live DB.

## Recency cutoff
```sql
-- Last scan was 18:15; use this for "new since last scan"
created_at > '2026-08-29 18:15:00'
-- Or more generally: NOW() - INTERVAL '6 hours'
```

## 1. marketplace_listings — new listings + GPU scan
```sql
-- New STEAL/EXCELLENT_DEAL items since last scan
SELECT id, title, flip_score, deal_tier, discount_pct, price, market_value, url, created_at
FROM public.marketplace_listings
WHERE created_at > '2026-08-29 18:15:00'
  AND deal_tier IN ('STEAL','EXCELLENT_DEAL','SNATCH','INSANE','GREAT_DEAL')
ORDER BY created_at DESC;

-- GPU scan (Tesla M40/K80 currently active on eBay)
SELECT id, title, deal_tier, discount_pct, price, market_value, url, created_at
FROM public.marketplace_listings
WHERE created_at > '2026-08-29 18:15:00'
  AND (title ILIKE '%MI50%' OR title ILIKE '%V100%' OR title ILIKE '%A2000%'
       OR title ILIKE '%Tesla M40%' OR title ILIKE '%Tesla K80%'
       OR title ILIKE '%RTX%' OR title ILIKE '%Radeon%');

-- Buy Score computed (no buy_score column exists)
SELECT id, title, price, market_value,
       ROUND((market_value/NULLIF(price,0))*100) AS buy_score
FROM public.marketplace_listings
WHERE last_seen > '2026-08-29 18:15:00'
  AND market_value IS NOT NULL AND price > 0
  AND (market_value / price) > 2.0
  AND status = 'active';
```

## 2. deal_pipeline — DIDS grading engine
```sql
-- All 9 status enum values (verified via pg_enum)
SELECT enumlabel FROM pg_enum
WHERE enumtypid = (SELECT oid FROM pg_type WHERE typname='deal_status')
ORDER BY enumsortorder;

-- Status distribution
SELECT status, COUNT(*) as cnt,
       COUNT(*) FILTER (WHERE dids_score > 0) as scored
FROM public.deal_pipeline
GROUP BY status ORDER BY cnt DESC;

-- Newly DISCOVERED or GRADED since last scan
SELECT deal_id, title, tier, status, dids_score, acquisition_cost, estimated_resale
FROM public.deal_pipeline
WHERE created_at > '2026-08-29 18:15:00'
ORDER BY created_at DESC;

-- GPU deals in pipeline (sorted by dids_score)
SELECT deal_id, title, tier, dids_score, acquisition_cost, estimated_resale
FROM public.deal_pipeline
WHERE status = 'GRADED' AND (title ILIKE '%GPU%' OR title ILIKE '%A2000%' OR title ILIKE '%RTX%' OR title ILIKE '%Tesla%')
ORDER BY dids_score DESC;
```

## 3. crypto_intel_log
```sql
-- Actionable alerts since last scan (exclude social_signal noise)
SELECT id, project_name, influencer_name, intel_type, severity, summary, discovered_at
FROM public.crypto_intel_log
WHERE discovered_at > '2026-08-29 18:15:00'
  AND intel_type NOT IN ('social_signal','general')
ORDER BY discovered_at DESC;

-- Type distribution in 24h (to spot noise patterns)
SELECT intel_type, severity, COUNT(*) as cnt,
       MAX(discovered_at) as latest
FROM public.crypto_intel_log
WHERE discovered_at > NOW() - INTERVAL '24 hours'
GROUP BY intel_type, severity
ORDER BY cnt DESC;
```

## 4. business_prospects (MLM)
```sql
-- MLM prospects count + recent
SELECT COUNT(*) as total,
       COUNT(CASE WHEN industry_sector ILIKE '%network%' THEN 1 END) as mlm_count,
       COUNT(CASE WHEN created_at > NOW() - INTERVAL '6 hours' THEN 1 END) as new_6h
FROM public.business_prospects;

-- Recent MLM + recent additions
SELECT id, company_name, industry_sector, prospect_stage, estimated_value, created_at
FROM public.business_prospects
WHERE industry_sector ILIKE '%network%'
  AND (created_at > '2026-08-29 18:15:00'
       OR updated_at > '2026-08-29 18:15:00')
ORDER BY created_at DESC;
```

## 5. content_ideas (SEO)
```sql
-- New high-volume keywords since last scan (NOTE: seo_search_volume is NEVER populated)
SELECT id, title, seo_primary_keyword, seo_search_volume, idea_score, status, lifecycle_stage, suggested_at
FROM public.content_ideas
WHERE suggested_at > '2026-08-29 18:15:00'
  AND seo_primary_keyword IS NOT NULL
ORDER BY seo_search_volume DESC NULLS LAST;

-- Recent suggestions (catch ideas without volume data)
SELECT id, title, seo_primary_keyword, seo_search_volume, idea_score, status, lifecycle_stage, suggested_at, source_agent
FROM public.content_ideas
WHERE suggested_at > NOW() - INTERVAL '24 hours'
ORDER BY suggested_at DESC;
```

## 6. knowledge_bridge push
```sql
-- Verify before INSERT
SELECT to_regclass('public.knowledge_bridge');
-- Expected: public.knowledge_bridge
\d public.knowledge_bridge;

-- INSERT (verified working)
INSERT INTO public.knowledge_bridge
  (source_agent, target_agent, message, urgency, created_at)
VALUES
  ('altair', 'dealsdesk', '[YOUR MESSAGE HERE]', 'high', NOW());

-- Verify push landed
SELECT id, source_agent, target_agent, urgency, created_at,
       SUBSTRING(message, 1, 60) as msg_preview
FROM public.knowledge_bridge
WHERE source_agent = 'altair'
  AND created_at > NOW() - INTERVAL '10 minutes'
ORDER BY created_at DESC;
```

## Midnight scan findings summary (Aug 30 00:06 CT)
| Table | New since 18:15 | Key finding |
|---|---|---|
| marketplace_listings | 569 net new (37,336 total) | 12 Tesla M40/K80 GPU listings @ 18:39, 8 STEAL non-GPU |
| deal_pipeline | 0 discovered, 0 graded | DIDS wired (2,501 GRADED + 5,042 SCRAPPED). RTX A2000 in pipeline |
| crypto_intel_log | 0 actionable | 360 social_signal (noise), 0 new scams/launches |
| business_prospects | 0 new MLM | 647 total, 542 MLM, 0 new since 6PM |
| content_ideas | 0 new | 110 total, 0 with seo_search_volume populated |
