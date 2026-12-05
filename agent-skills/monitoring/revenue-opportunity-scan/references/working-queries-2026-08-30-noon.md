# Working Queries — Aug 30 Noon CT Revenue Scan

## Connection
All queries against `ecosystem_central.public` via local socket:
```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central
```
**CRITICAL: Always include `-d ecosystem_central`.** Without it, psql connects to the default DB (often `altair` or `successbrian`), and `INSERT INTO public.knowledge_bridge` silently writes to the WRONG table.

## Table existence verification
```sql
SELECT to_regclass('ecosystem_central.public.marketplace_listings') as ml,
       to_regclass('ecosystem_central.public.deal_pipeline') as dp,
       to_regclass('ecosystem_central.public.crypto_intel_log') as cil,
       to_regclass('ecosystem_central.public.knowledge_bridge') as kb;
-- ALL return non-null = tables EXIST

SELECT to_regclass('altair.mlm_companies') as mlm;
-- Returns: altair.mlm_companies

SELECT to_regclass('altair.content_ideas') as ci;
-- Returns: altair.content_ideas
```

## 1. marketplace_listings — STEAL/INSANE tier deals + GPU mispricing
```sql
-- STEAL/INSANE tier deals (last 6 hours)
SELECT id, title, price, deal_tier, source, created_at,
       CASE WHEN deal_tier = 'STEAL' THEN 'HIGH'
            WHEN deal_tier = 'INSANE' THEN 'URGENT'
            ELSE 'NORMAL' END as priority
FROM marketplace_listings
WHERE deal_tier IN ('STEAL', 'INSANE')
  AND status = 'active'
  AND created_at > NOW() - INTERVAL '6 hours'
ORDER BY created_at DESC;

-- GPU mispricing (MI50/V100/A2000/Tesla M40/K80)
SELECT id, title, price, deal_tier, source, created_at
FROM marketplace_listings
WHERE created_at > NOW() - INTERVAL '6 hours'
  AND (
    title ILIKE '%MI50%' OR title ILIKE '%V100%' OR title ILIKE '%A2000%'
    OR title ILIKE '%Tesla M40%' OR title ILIKE '%Tesla K80%'
  )
  AND status = 'active'
ORDER BY created_at DESC;

-- Result (Aug 30 noon): 20 STEAL items. Key finds:
-- HP Z2 Mini G3 i7-6700/16GB @ $51.99 → MV $250 (STEAL, HIGH)
-- HP Z2 Mini G4 i7-8700/16GB @ $200 → MV $400+ (STEAL, URGENT)
-- Lot 16 Dell CPU Towers @ $115 → MV $200+ (STEAL, HIGH)
-- Nvidia Quadro K6000 12GB @ $90 → SCAM? flagged BLOCK
-- Multiple Ryzen CPU/board combos (STEAL tier) at jawa.gg
```

## 2. deal_pipeline — DIDS grading engine status
```sql
-- Verify DIDS is wired: dids_score > 0 = scored
SELECT status,
       COUNT(*) FILTER (WHERE dids_score > 0) AS scored,
       COUNT(*) AS total,
       MAX(dids_score),
       MAX(updated_at)
FROM public.deal_pipeline
WHERE created_at >= NOW() - INTERVAL '24 hours'
GROUP BY status;

-- All-time status distribution
SELECT status, COUNT(*) as total,
       COUNT(*) FILTER (WHERE dids_score > 0) as scored,
       MAX(dids_score) as max_score
FROM public.deal_pipeline
GROUP BY status;

-- Result (Aug 30 noon): DIDS WIRED. 7,544 total.
-- 2,501 GRADED (all dids_score > 0), 5,042 SCRAPPED.
-- 1 new deal created in 24h: Beelink SER8 (Ryzen 7 8845HS)
--   dids_score=170.77, tier=INSANE, acq $170.77, est resale $555
--   → Gross margin $384. This confirms DIDS grading is wired at ingest.
```

## 3. crypto_intel_log — last 6 hours
```sql
-- All entries (last 6 hours)
SELECT id, source_name, project_name, intel_type, severity, summary, discovered_at
FROM crypto_intel_log
WHERE discovered_at > NOW() - INTERVAL '6 hours'
ORDER BY discovered_at DESC;

-- Actionable only (exclude social_signal/info trending noise)
SELECT id, source_name, project_name, intel_type, severity, summary, discovered_at
FROM crypto_intel_log
WHERE discovered_at > NOW() - INTERVAL '6 hours'
  AND (intel_type NOT IN ('social_signal') OR severity NOT IN ('info'));

-- Result: 10 entries, ALL CoinGecko social_signal/info (trending coins).
-- Trending: Zylo Ecosystem, Helium, Pons, Seeker, Pump.fun, Solana, Cash Cat, etc.
-- 0 actionable alerts. No scam alerts or influencer movements.
```

## 4. altair.mlm_companies — new companies / status changes
```sql
-- New or updated companies (last 6 hours)
SELECT id, name, status, founders, website, scam_type, updated_at, created_at
FROM altair.mlm_companies
WHERE updated_at > NOW() - INTERVAL '6 hours'
   OR created_at > NOW() - INTERVAL '6 hours'
ORDER BY updated_at DESC, created_at DESC;

-- Count by status
SELECT status, COUNT(*) as cnt, MAX(updated_at) as last_update
FROM altair.mlm_companies
GROUP BY status;

-- Result: 0 new, 0 status changes. Table frozen.
-- DO NOT confuse with ecosystem_central.public.business_prospects
-- (different table, different content: 539 business prospects, not MLM companies)
```

## 5. altair.content_ideas — new high-volume keywords
```sql
-- New content ideas (last 6 hours)
SELECT id, title, target_keyword, search_volume, competition,
       trend_direction, monetization_angle, status, created_at
FROM altair.content_ideas
WHERE created_at > NOW() - INTERVAL '6 hours'
ORDER BY created_at DESC;

-- High-volume keywords (search_volume is TEXT, convert for numeric compare)
SELECT id, title, target_keyword, search_volume, competition,
       trend_direction, monetization_angle, status, created_at
FROM altair.content_ideas
WHERE search_volume::int > 5000
ORDER BY search_volume::int DESC;

-- Result: 0 new keywords in last 6 hours. 0 high-volume entries.
```

## 6. knowledge_bridge — KB push
```sql
-- Verify table
SELECT to_regclass('ecosystem_central.public.knowledge_bridge');
-- Returns: public.knowledge_bridge ✓

-- Insert pattern (7 KBs pushed Aug 30 noon scan)
INSERT INTO public.knowledge_bridge (target, source, message, created_at)
VALUES
  ('dealsdesk', 'altair_revenue_scan',
   'STEAL ALERT: HP Z2 Mini G3 i7-6700 16GB RAM listed at $51.99 on Public Surplus. Market value ~$250. POTENTIAL: $198 profit per unit. ACTION: Immediate buy check + flip evaluation.',
   NOW()),
  ('dealsdesk', 'altair_revenue_scan',
   'STEAL ALERT: HP Z2 Mini G4 i7-8700 16GB RAM listed at $200 on Public Surplus. Market value ~$400+. POTENTIAL: $200+ profit per unit. ACTION: Immediate buy check.',
   NOW()),
  ('dealsdesk', 'altair_revenue_scan',
   'DIDS ENGINE ACTIVE: Beelink SER8 Mini PC (Ryzen 7 8845HS) graded INSANE tier with dids_score=170.77. Acquisition $170.77, Est resale $555. POTENTIAL: $384 gross. DIDS grading is wired into pipeline.',
   NOW());
```

## Key Corrections from This Scan

1. **MLM companies table:** Use `altair.mlm_companies`, NOT `ecosystem_central.public.business_prospects`. The business_prospects table is a separate table with different content (business prospects, not MLM companies).

2. **Content ideas table:** Use `altair.content_ideas`, NOT `ecosystem_central.public.content_ideas` (which either doesn't exist or has a different schema). The altair schema version has title, target_keyword, search_volume (text), competition, trend_direction, monetization_angle, status, priority.

3. **Knowledge bridge table:** `ecosystem_central.public.knowledge_bridge` has columns: `id, target, source, message, created_at`. The INSERT uses `target` (not `target_agent`) and `source` (not `source_agent`). Verified working INSERTs.

4. **Database in connection string:** Always `-d ecosystem_central` to avoid writing to the wrong knowledge_bridge table.
