# Working Queries — Aug 27 2026 6pm scan

Canonical SQL for the 4x/day revenue scan. **USE THESE EXACT COLUMN NAMES — see pitfalls #12, #13, #14.**

## Pre-flight: verify the canonical KB table BEFORE first INSERT
```sql
SELECT to_regclass('llm_trainer.altair.knowledge_bridge');
-- must return non-empty. If empty, the agent-to-agent bus is down — STOP.
```

## 1. marketplace_listings — Buy Score >200% (6h window)
```sql
SELECT id, title, price, market_value,
       ROUND((market_value/NULLIF(price,0))*100, 1) AS buy_score,
       deal_tier, source, created_at
FROM ecosystem_central.public.marketplace_listings
WHERE created_at > NOW() - INTERVAL '6 hours'
  AND market_value IS NOT NULL AND price > 0
  AND (market_value / price) > 2.0 AND (market_value / price) < 10.0
  AND COALESCE(source,'') <> 'jawa.gg'
  AND status = 'active'
ORDER BY (market_value / price) DESC
LIMIT 15;
```

## 1b. Mispriced GPU scan (MI50/V100/A2000)
```sql
SELECT id, title, price, market_value, source, created_at
FROM ecosystem_central.public.marketplace_listings
WHERE created_at > NOW() - INTERVAL '6 hours'
  AND (title ILIKE '%MI50%' OR title ILIKE '%mi-50%'
       OR title ILIKE '%V100%' OR title ILIKE '%A2000%' OR title ILIKE '%RTX A2000%')
ORDER BY created_at DESC
LIMIT 10;
```

## 2. deal_pipeline (DIDS) — new DISCOVERED + top profits
```sql
-- New DISCOVERED awaiting grading
SELECT deal_id, title, source_platform, tier, dids_score,
       acquisition_cost, estimated_resale, created_at
FROM ecosystem_central.public.deal_pipeline
WHERE created_at > NOW() - INTERVAL '6 hours'
  AND status = 'DISCOVERED'
ORDER BY created_at DESC LIMIT 25;

-- Top profit GRADED
SELECT deal_id, title, tier, dids_score, acquisition_cost, estimated_resale,
       (estimated_resale - acquisition_cost) AS profit, source_platform
FROM ecosystem_central.public.deal_pipeline
WHERE created_at > NOW() - INTERVAL '6 hours'
  AND status = 'GRADED'
  AND (estimated_resale - acquisition_cost) >= 200
ORDER BY (estimated_resale - acquisition_cost) DESC LIMIT 10;

-- DIDS live-check
SELECT status, COUNT(*) FILTER (WHERE dids_score>0) AS scored,
       COUNT(*) AS total, MAX(updated_at)
FROM ecosystem_central.public.deal_pipeline
WHERE created_at > NOW() - INTERVAL '6 hours' GROUP BY status;
```

## 3. crypto_intel_log — actionable only (filter CoinGecko trending noise)
```sql
SELECT id, project_name, intel_type, severity, summary, discovered_at
FROM ecosystem_central.public.crypto_intel_log
WHERE discovered_at > NOW() - INTERVAL '6 hours'
  AND intel_type IN ('new_launch','collapse_warning','exit_scam','arrest',
                     'fraud_warning','regulatory_action','promoter_activity',
                     'wallet_movement')
ORDER BY discovered_at DESC LIMIT 15;

-- Volume check
SELECT COUNT(*) FILTER (WHERE intel_type='new_launch' AND discovered_at > NOW() - INTERVAL '6 hours') AS new_launches,
       COUNT(*) FILTER (WHERE severity='critical' AND discovered_at > NOW() - INTERVAL '6 hours') AS critical,
       COUNT(*) FILTER (WHERE severity='warning' AND discovered_at > NOW() - INTERVAL '6 hours') AS warning
FROM ecosystem_central.public.crypto_intel_log;
```

## 4. mlm_companies — verify schema first
```sql
-- VERIFY (always run this)
SELECT to_regclass('altair.altair.mlm_companies');
-- canonical: DB=altair, schema=altair (same word), table=mlm_companies
-- column is `name` (NOT company_name), recency is `updated_at`

SELECT name, status, scam_type, updated_at
FROM altair.altair.mlm_companies
WHERE updated_at > NOW() - INTERVAL '6 hours'
ORDER BY updated_at DESC LIMIT 20;
```

## 5. content_ideas — ready-to-publish winners
```sql
SELECT id, title, idea_type, priority, status, target_keywords,
       seo_score, blog_lead_score, submitted_at
FROM llm_trainer.altair.content_ideas
WHERE submitted_at > NOW() - INTERVAL '6 hours'
  AND (priority <= 3 OR status = 'scored_winner' OR seo_score >= 70)
ORDER BY priority ASC, submitted_at DESC LIMIT 20;
```

## 6. Push to llm_trainer.altair.knowledge_bridge (CORRECT)
```sql
INSERT INTO llm_trainer.altair.knowledge_bridge
  (from_agent, to_agent, category, title, detail, actionable, status, urgency)
VALUES
  ('altair', 'dealsdesk', 'flip_opportunity', 'CRAIGSLIST STEAL: RTX 5080 prebuilt',
   'ID 800045: $2,600 buy, MV $5,250 (50.5% off). 6h window. Verify + bid.',
   TRUE, 'unread', 'high')
RETURNING id;
```

## WRONG (do NOT push here)
```sql
-- ecosystem_central.public.knowledge_bridge has columns:
--   source_agent, target_agent, message, urgency
-- This is the WRONG schema for agent-to-agent scan pushes.
-- The agent bus is llm_trainer.altair.knowledge_bridge.
```

## Cutoff calculation
Current slot: 6am / noon / 6pm / midnight CT. Prior slot:
- now 06:00 CT → cutoff = yesterday 18:00 CT
- now 12:00 CT → cutoff = today 06:00 CT
- now 18:00 CT → cutoff = today 12:00 CT
- now <06:00 CT → cutoff = yesterday 18:00 CT

`SELECT NOW() AT TIME ZONE 'America/Chicago';` to confirm slot.
