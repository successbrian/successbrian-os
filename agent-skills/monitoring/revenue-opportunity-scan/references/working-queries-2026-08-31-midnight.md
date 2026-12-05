# Working SQL — Midnight Scan Aug 31, 2026

## Databases
- **ecosystem_central** (`psql -d ecosystem_central -h /var/run/postgresql -U successbrian`): marketplace_listings, deal_pipeline, crypto_intel_log
- **altair** (`psql -d altair -h /var/run/postgresql -U successbrian`): mlm_companies (schema `altair`), content_ideas (schema `altair`), knowledge_bridge (schema `public`)

## Cutoff: get last scan timestamp
```sql
-- Run FIRST, via altair DB
SELECT MAX(created_at) FROM public.knowledge_bridge WHERE source = 'altair_revenue_scan';
-- Result: 2026-08-30 18:05:55.595043-05
-- Use this as cutoff for all tables
```

## Table 1: marketplace_listings (ecosystem_central.public)
```sql
-- Recent STEAL/SNATCH listings
SELECT id, title, price, market_value, discount_pct, deal_tier, category, created_at, last_seen
FROM public.marketplace_listings
WHERE last_seen > '<cutoff>' AND archived = false
  AND (deal_tier IN ('STEAL','SNATCH') OR discount_pct > 100)
ORDER BY flip_score DESC NULLS LAST, created_at DESC LIMIT 30;

-- GPU mispricing scan
SELECT id, title, price, market_value, deal_tier, created_at
FROM public.marketplace_listings
WHERE (title ILIKE '%MI50%' OR title ILIKE '%V100%' OR title ILIKE '%A2000%' OR title ILIKE '%A4000%')
  AND last_seen > '<cutoff>' AND archived = false
ORDER BY created_at DESC LIMIT 30;
```

## Table 2: deal_pipeline (ecosystem_central.public)
```sql
-- New deals since last scan
SELECT deal_id, source_platform, external_listing_id, title, status, tier, dids_score,
  acquisition_cost, estimated_resale, created_at, updated_at
FROM public.deal_pipeline
WHERE created_at > '<cutoff>' ORDER BY created_at DESC LIMIT 30;

-- DIDS grading engine status
SELECT status, count(*) FILTER (WHERE dids_score>0) AS scored, count(*) AS total, max(dids_score)
FROM public.deal_pipeline GROUP BY status;

-- Status enum values (only GRADED + SCRAPPED have data)
-- DISCOVERED|GRADED|RESERVED|ACQUIRED|IN_REPAIR|LISTED|SOLD|SETTLED|SCRAPPED
-- Actual data: only GRADED (2501) + SCRAPPED (5042) = 7544 total
```

## Table 3: crypto_intel_log (ecosystem_central.public)
```sql
-- New intel since last scan
SELECT id, source_name, project_name, influencer_name, intel_type, severity, summary, created_at
FROM public.crypto_intel_log
WHERE created_at > '<cutoff>' ORDER BY created_at DESC LIMIT 30;

-- Intel type breakdown
SELECT intel_type, severity, COUNT(*) FROM public.crypto_intel_log
WHERE created_at > '<cutoff>' GROUP BY intel_type, severity ORDER BY COUNT(*) DESC;
-- ONLY actionable: collapse_warning, promoter_activity (critical/high)
-- social_signal/info = noise, skip
```

## Table 4: mlm_companies (altair.mlm_companies)
```sql
-- New companies since last scan
SELECT id, name, status, website, created_at FROM altair.mlm_companies
WHERE created_at > '<cutoff>' ORDER BY created_at DESC LIMIT 20;

-- Status changes since last scan
SELECT id, name, status, updated_at FROM altair.mlm_companies
WHERE updated_at > '<cutoff>' AND created_at <= '<cutoff>'
ORDER BY updated_at DESC LIMIT 20;

-- Total count
SELECT COUNT(*) FROM altair.mlm_companies;
-- 937 total. last_scraped_at = Aug 13 (stale).
```

## Table 5: content_ideas (altair.altair.content_ideas)
```sql
-- Columns: id, title, source_url, content_type, status, priority, target_keyword,
--   search_volume(text), competition, trend_direction, monetization_angle,
--   launch_date, creator_name, price_point, niche, notes, created_at, updated_at

-- New ideas since last scan
SELECT id, title, search_volume, priority, target_keyword, created_at
FROM altair.content_ideas WHERE created_at > '<cutoff>' ORDER BY created_at DESC LIMIT 20;

-- High-volume keywords ready
SELECT id, title, search_volume, priority, target_keyword, monetization_angle
FROM altair.content_ideas
WHERE search_volume = 'HIGH' ORDER BY priority DESC, created_at DESC LIMIT 15;

-- Search volume distribution
SELECT search_volume, COUNT(*) FROM altair.content_ideas GROUP BY search_volume ORDER BY COUNT(*) DESC;
-- HIGH=7, MEDIUM=5, LOW=8, (empty)=3

-- Distinct statuses
SELECT DISTINCT status FROM altair.content_ideas;
-- ALL rows have status='new' (no 'ready'/'suggested' status exists)
```

## KB push (altair.public.knowledge_bridge)
```sql
-- Verified columns: id, target, source, message, created_at
INSERT INTO public.knowledge_bridge (source, target, message, created_at)
VALUES ('altair_revenue_scan', 'dealsdesk', 'MESSAGE_HERE', NOW());

-- Check last scan timestamp
SELECT MAX(created_at) FROM public.knowledge_bridge WHERE source = 'altair_revenue_scan';
```

## Key takeaways from Aug 31 scan
- marketplace_listings: 8 STEAL/SNATCH listings (DL380e G8 $50/MV$296, Oracle X4-2L $75/MV$296)
- deal_pipeline: 0 new, DIDS wired (7544 scored, enum=GRADED/SCRAPPED only)
- crypto_intel_log: 15 new, ALL CoinGecko social_signal/info (noise)
- mlm_companies: 0 new, 0 changes, 937 total (stale)
- content_ideas: 0 new, 7 HIGH-volume keywords ready (all status='new')
