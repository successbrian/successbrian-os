# Working Queries — Sep 7 2026 6am CT Scan

## Connection
```bash
psql -h /var/run/postgresql -U successbrian -d <db>
```
No password needed over local socket. TCP `-h 100.118.53.47` fails auth.

## KB cutoff query
```sql
SELECT MAX(created_at) FROM altair.public.knowledge_bridge WHERE source = 'altair_revenue_scan';
```
Run with `psql -d altair`.

## marketplace_listings (new flips >200% buy score)
```sql
SELECT id, source, title, price, market_value, discount_pct, flip_score, deal_tier, created_at
FROM public.marketplace_listings
WHERE created_at >= '<cutoff>'
  AND status = 'active'
  AND market_value IS NOT NULL
  AND price > 0
  AND (market_value / price) > 2.0
  AND source NOT IN ('jawa.gg', 'ebay_typo_sniper')   -- fake comps
  AND title NOT ILIKE '%fan%'
  AND title NOT ILIKE '%bracket%'
  AND title NOT ILIKE '%adapter%'
  AND title NOT ILIKE '%cable%'
  AND title NOT ILIKE '%kit%'
ORDER BY (market_value::float / price) DESC
LIMIT 20;
```

## GPU mispricing
```sql
SELECT id, source, title, price, market_value, discount_pct, flip_score, deal_tier, created_at
FROM public.marketplace_listings
WHERE created_at >= '<cutoff>'
  AND status = 'active'
  AND (title ILIKE '%MI50%' OR title ILIKE '%V100%' OR title ILIKE '%A2000%'
       OR title ILIKE '%Tesla M40%' OR title ILIKE '%Tesla K80%')
  AND title NOT ILIKE '%fan%'
  AND title NOT ILIKE '%bracket%'
  AND title NOT ILIKE '%adapter%'
  AND title NOT ILIKE '%cable%'
  AND title NOT ILIKE '%kit%'
ORDER BY created_at DESC;
```

## deal_pipeline (DIDS) status + staleness
```sql
-- New deals since cutoff
SELECT deal_id, title, status, dids_score, acquisition_cost, estimated_resale, created_at
FROM public.deal_pipeline
WHERE created_at >= '<cutoff>'
ORDER BY created_at DESC;

-- Overall health
SELECT status, COUNT(*) AS total, COUNT(*) FILTER (WHERE dids_score > 0) AS scored, MAX(updated_at)
FROM public.deal_pipeline
GROUP BY status;

-- Engine staleness (CRITICAL)
SELECT MAX(graded_at) AS last_graded, COUNT(*) AS total,
       COUNT(*) FILTER (WHERE tier = 'F') AS f_tier,
       COUNT(*) FILTER (WHERE tier NOT IN ('F', NULL)) AS abcde_tier
FROM public.grading_results;
```

## crypto_intel_log (actionable only)
```sql
SELECT id, project_name, influencer_name, intel_type, severity, summary, discovered_at
FROM public.crypto_intel_log
WHERE discovered_at >= '<cutoff>'
  AND intel_type NOT IN ('social_signal', 'general', 'info')
  AND severity IN ('critical', 'high')
ORDER BY discovered_at DESC
LIMIT 15;
```

## business_prospects (MLM)
```sql
SELECT id, company_name, industry_sector, prospect_stage, estimated_value, updated_at, created_at
FROM public.business_prospects
WHERE updated_at >= '<cutoff>' OR created_at >= '<cutoff>'
  AND industry_sector ILIKE '%network%'
ORDER BY updated_at DESC
LIMIT 20;
```

## content_ideas (SEO)
```sql
SELECT id, title, priority, status, target_keyword, search_volume, created_at
FROM altair.content_ideas
WHERE created_at >= '<cutoff>'
ORDER BY created_at DESC
LIMIT 20;
```

## inv_inventory (revenue leak)
```sql
SELECT id, sku, status, purchased_price, resale_target, profit, acquired_at, listed_at, sold_at
FROM public.inv_inventory
WHERE purchased_price IS NOT NULL
  AND purchased_price > 0
  AND resale_target IS NOT NULL
ORDER BY acquired_at DESC
LIMIT 20;
```

## agent_dreams (pre-scan critical)
```sql
SELECT from_agent, category, title, left(dream_summary, 300) AS summary, created_at
FROM altair.agent_dreams
WHERE created_at >= '<cutoff>'
  AND flags_for_human = true
ORDER BY created_at DESC
LIMIT 10;
```

## KB push
```sql
INSERT INTO altair.public.knowledge_bridge (source, target, message, created_at)
VALUES ('altair_revenue_scan', 'dealsdesk', '...', NOW());
```
