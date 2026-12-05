# Working Queries — Aug 29 6PM CT Revenue Scan

## Connection
All queries against `ecosystem_central.public` via local socket:
```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central
```

## Table existence verification
```sql
SELECT to_regclass('ecosystem_central.public.deal_pipeline') as dp,
       to_regclass('ecosystem_central.public.crypto_intel_log') as clog,
       to_regclass('ecosystem_central.public.content_ideas') as cideas,
       to_regclass('ecosystem_central.public.business_prospects') as bp,
       to_regclass('ecosystem_central.public.knowledge_bridge') as kb;
-- ALL return non-null = all tables EXIST
```

## 1. marketplace_listings — Buy Score > 200% + GPU mispricing
```sql
-- Buy Score: (market_value/price)*100, max flip_score=100 (NOT a buy score)
SELECT id, title, price, market_value, discount_pct, deal_tier, flip_tier,
       ROUND((market_value/NULLIF(price,0))*100) AS buy_score
FROM public.marketplace_listings
WHERE last_seen >= '2026-08-29 12:00:00-05'  -- noon cutoff
  AND market_value IS NOT NULL AND price > 0
  AND (market_value / price) > 2.0
  AND status = 'active';

-- GPU mispricing scan
SELECT id, title, price, discount_pct, deal_tier, source, last_seen
FROM public.marketplace_listings
WHERE last_seen >= '2026-08-29 12:00:00-05'
  AND (title ILIKE '%A2000%' OR title ILIKE '%MI50%' OR title ILIKE '%V100%');

-- Result: 0 items with buy_score > 200. 0 new GPU listings since noon.
```

## 2. deal_pipeline — DIDS grading engine
```sql
-- DIDS IS WIRED: dids_score column exists
SELECT deal_id, source_platform, title, status, tier, dids_score,
       acquisition_cost, estimated_resale,
       ROUND(estimated_resale - acquisition_cost, 2) as potential_profit,
       created_at, updated_at
FROM public.deal_pipeline
WHERE dids_score > 0
ORDER BY dids_score DESC
LIMIT 20;

-- Status distribution
SELECT status, tier, COUNT(*) as cnt,
       MAX(dids_score) as max_score,
       ROUND(AVG(dids_score), 2) as avg_score
FROM public.deal_pipeline
GROUP BY status, tier
ORDER BY max_score DESC NULLS LAST;

-- Result: DIDS WIRED. 2,472 rows. Status enum: GRADED / SCRAPPED.
-- Top: RTX 3090 (dids_score 9999, acq $4.97, resale $850).
-- 0 new deals since noon cutoff.
```

## 3. crypto_intel_log — last 6 hours
```sql
SELECT id, intel_type, severity, project_name, influencer_name, summary, discovered_at
FROM public.crypto_intel_log
WHERE discovered_at >= NOW() - INTERVAL '6 hours'
ORDER BY discovered_at DESC
LIMIT 20;

-- Actionable alerts (exclude social_signal)
SELECT id, intel_type, severity, project_name, summary, discovered_at
FROM public.crypto_intel_log
WHERE discovered_at >= NOW() - INTERVAL '6 hours'
  AND (intel_type != 'social_signal' OR severity != 'info');

-- Result: 20 entries, all social_signal/info (CoinGecko trending). 0 actionable.
```

## 4. business_prospects — MLM companies (no mlm_companies table)
```sql
SELECT id, company_name, industry_sector, prospect_stage, source, estimated_value, created_at
FROM public.business_prospects
WHERE industry_sector ILIKE '%network%'
ORDER BY created_at DESC;

-- Count by source
SELECT source, COUNT(*) as cnt, MAX(created_at) as latest
FROM public.business_prospects
WHERE industry_sector ILIKE '%network%'
GROUP BY source
ORDER BY latest DESC;

-- Result: 539 MLM prospects. 0 new since noon. GVO in negotiation.
```

## 5. content_ideas — high-volume NEW keywords
```sql
-- SEO keywords (public.content_ideas)
SELECT id, seo_primary_keyword, seo_search_volume, seo_keyword_difficulty,
       title, idea_score, status, suggested_at
FROM public.content_ideas
WHERE seo_search_volume > 1000 AND status = 'NEW'
ORDER BY seo_search_volume DESC;

-- Affiliate launch reviews (altair.content_ideas)
SELECT id, title, category, priority, status, created_at
FROM altair.content_ideas
WHERE created_at >= '2026-08-29 05:00:00'
ORDER BY created_at DESC;

-- Result: 0 NEW high-volume keywords. 3 affiliate launch reviews found.
```

## 6. knowledge_bridge — KB push (CORRECTED TARGET)
```sql
-- Verify table
SELECT to_regclass('ecosystem_central.public.knowledge_bridge');
-- Returns: public.knowledge_bridge

-- Insert
INSERT INTO public.knowledge_bridge
    (source_agent, target_agent, message, urgency, created_at)
VALUES
    ('altair', 'dealsdesk', 'message text', 'high', NOW());
```
