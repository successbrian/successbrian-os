# Midnight CT Scan — Sep 3 2026 (00:00) — Working Queries & Findings

## Connection
```bash
psql -h /var/run/postgresql -U successbrian -d ecosystem_central
```
Local socket confirmed working (Sep 2 session). TCP `-h 100.118.53.47` now fails (`fe_sendauth: no password supplied`).

## marketplace_listings (new flips + GPU watch)
```sql
-- Buy Score > 200% (compute as market_value/price*100, no stored buy_score)
SELECT id, title, price, market_value, ROUND((market_value/NULLIF(price,0))*100) AS buy_score,
       flip_score, deal_tier, source, created_at
FROM public.marketplace_listings
WHERE created_at >= '<cutoff>'
  AND market_value IS NOT NULL AND price > 0
  AND (market_value / price) > 2.0
  AND status = 'active'
ORDER BY buy_score DESC;

-- GPU mispricing (MI50, V100, A2000, MI300, H100, A100) — exclude accessory false positives
SELECT id, title, price, deal_tier, source, created_at
FROM public.marketplace_listings
WHERE created_at >= '<cutoff>'
  AND (title ILIKE '%mi50%' OR title ILIKE '%v100%' OR title ILIKE '%a2000%'
       OR title ILIKE '%mi300%' OR title ILIKE '%h100%' OR title ILIKE '%a100%')
  AND title NOT ILIKE '%bracket%' AND title NOT ILIKE '%fan%' AND title NOT ILIKE '%shroud%'
  AND status = 'active'
ORDER BY created_at DESC;
```

## deal_pipeline (DIDS grading engine check)
```sql
-- Engine wired? Check new DISCOVERED rows have dids_score > 0
SELECT status, COUNT(*) FILTER (WHERE dids_score > 0) AS scored,
       COUNT(*) AS total, MAX(updated_at)
FROM public.deal_pipeline
WHERE created_at >= '<cutoff>'
GROUP BY status;

-- Staleness signal: grading_results.graded_at
SELECT MAX(graded_at), COUNT(*) FROM public.grading_results;
-- If >20 days stale and 90%+ F-tier → flag to DealsDesk
```

## crypto_intel_log (actionable only)
```sql
SELECT id, intel_type, project_name, influencer_name, severity, source_name, discovered_at
FROM public.crypto_intel_log
WHERE discovered_at >= '<cutoff>'
  AND intel_type NOT IN ('social_signal', 'general')
  AND severity IN ('critical', 'high', 'warning')
ORDER BY discovered_at DESC;
```

## altair.mlm_companies — TABLE DOES NOT EXIST (CORRECTION)
```sql
-- Verified: SELECT to_regclass('altair.mlm_companies') returns NULL
-- SELECT table_schema, table_name FROM information_schema.tables WHERE table_name LIKE '%mlm%'; → 0 rows
-- NO MLM company table exists. Previous skill claims were wrong.
-- Only MLM data: public.business_prospects (filter industry_sector ILIKE '%network%')
```

## content_ideas (SEO) — ecosystem_central.public.content_ideas (NO seo_* cols)
```sql
-- Actual cols: source_agent, target_agent, stream_category, idea_type, title, hook,
-- key_points, data_evidence, priority, status, suggested_at, ...
-- NO seo_search_volume, seo_keyword_difficulty, seo_primary_keyword columns exist
SELECT id, title, stream_category, priority, suggested_at
FROM public.content_ideas
WHERE suggested_at >= '<cutoff>'
  AND status IN ('suggested','approved','in_progress')
ORDER BY suggested_at DESC;
```

## INVENTORY PIPELINE — NEW SCAN TARGET (Revenue Leak)
```sql
-- $265K potential profit stuck in sourced status
SELECT COUNT(*) as total,
       COUNT(*) FILTER (WHERE status = 'listed') as listed,
       COUNT(*) FILTER (WHERE status = 'sourced') as sourced,
       COUNT(*) FILTER (WHERE status = 'acquired') as acquired,
       COUNT(*) FILTER (WHERE status = 'sold') as sold,
       SUM(resale_target - purchased_price) as total_potential_profit
FROM public.inv_inventory
WHERE purchased_price IS NOT NULL AND resale_target IS NOT NULL;

-- Top stuck items
SELECT id, sku, status, purchased_price, resale_target,
       (resale_target - purchased_price) as potential_profit
FROM public.inv_inventory
WHERE purchased_price IS NOT NULL AND resale_target IS NOT NULL
ORDER BY potential_profit DESC LIMIT 10;
```

## knowledge_bridge push (CONFIRMED: ecosystem_central.altair.knowledge_bridge)
```sql
-- Columns: id, sender, target, subject, body, urgency, created_at, read_at
-- urgency CHECK: 'critical' | 'important' | 'routine' ONLY
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
VALUES ('altair', 'brian', 'SUBJECT', 'BODY', 'critical')
RETURNING id;
```
Run with: `psql -d ecosystem_central`

## CRITICAL INFRASTRUCTURE CHECK — agent_dreams (people_unified.altair.agent_dreams)
```sql
-- Check FIRST before revenue tables — reveals fleet kill switches
SELECT from_agent, category, created_at, left(dream_summary, 250)
FROM altair.agent_dreams
ORDER BY created_at DESC LIMIT 10;
```
**Sep 3 finding:** DeepSeek balance -$0.35 (18h since top-up), 00:00 search run (~$13) WILL FAIL. Burn rate ~$7.5/hr quiet windows. Manual top-up required at platform.deepseek.com/account (CloudFront blocks automated checks).

## KEY FINDINGS — Sep 3 00:00 CT

| Table | Finding | Revenue Impact | Action |
|-------|---------|----------------|--------|
| **agent_dreams** | DeepSeek balance -$0.35 | Fleet 50%+ capacity loss if 00:00 run fails | **MANUAL TOP-UP REQUIRED** (~$13) |
| **inv_inventory** | 236 items, $265K profit, 16 listed, 0 sold | $265,749 stalled | Move sourced→listed→acquired pipeline |
| **marketplace_listings** | 0 Buy Score >200% in 6h; 674 candidates at 06:00 flip engine | 5× STEAL RAM ~$200-227 profit each | Flip engine 19:00 timeout (eBay API) |
| **marketplace_listings** | RTX A2000 12GB $439 (GOOD_DEAL); A2000 4GB $179-251 (STEAL); V100 shrouds $19-38 | GPU flips available | No MI50/MI300X/H100/A100 in high tiers |
| **deal_pipeline** | 7,545 deals, DIDS scores all rows, last update Sep 1 (2 days) | Engine wired but stale | Continuous grader DISABLED (script missing) |
| **crypto_intel_log** | 30 entries/6h, ALL social_signal/info (CoinGecko) | $0 actionable | Noise only |
| **mlm_companies** | **TABLE DOES NOT EXIST** | N/A | Remove from scan |
| **content_ideas** | 0 new high-volume in 6h (no seo_* cols) | $0 new | No change |

## KB IDs Pushed
None pushed this scan — report delivered as final cron response per protocol.

---

## Corrections to Skill Canonical Map

1. **mlm_companies — REMOVE**. Table does not exist in any DB/schema. The Aug 31 "FINAL RECONCILIATION" claim was incorrect. Verified by `to_regclass('altair.mlm_companies')` → NULL and `information_schema.tables` → 0 rows.

2. **content_ideas (SEO) — ecosystem_central.public.content_ideas has NO seo_* columns**. The Aug 31 claim of `altair.altair.content_ideas` with search_volume(text) may also be stale. Verified `\d public.content_ideas` shows: source_agent, target_agent, stream_category, idea_type, title, hook, key_points, data_evidence, priority, status, suggested_at... NO seo_search_volume, seo_keyword_difficulty, seo_primary_keyword.

3. **inventory pipeline (inv_inventory) — ADD as 6th scan target**. $265K profit stalled. Columns: id, sku, status, purchased_price, resale_target, acquired_at, listed_at, sold_at, sale_price, profit.

4. **agent_dreams — ADD as PRE-SCAN CHECK (mandatory)**. Infrastructure kill switches cascade into empty revenue tables. Check DeepSeek balance, MSV poisoning, GotBackup convert engine status.

5. **KB push target — CONFIRMED ecosystem_central.altair.knowledge_bridge** (per Sep 2 6am session "definitively resolved"). Columns: sender, target, subject, body, urgency (critical|important|routine), created_at, read_at.

6. **flip_engine timeout pattern** — 19:00 run timed out (3600s) on eBay API calls. 06:00 run OK (674 candidates). Add async/batch or timeout increase to flip_engine.py.

7. **dealsdesk-continuous-grader DISABLED** — script `/home/agents/workspace/continuous_grader.py` missing since Aug 4. DIDS grading engine NOT wired despite skill claim.

8. **connection — LOCAL SOCKET ONLY** (`/var/run/postgresql`). TCP `-h 100.118.53.47` fails auth. All scan DBs reachable via local socket with `-U successbrian`.

9. **recency cutoff — use KB timestamp**: `SELECT MAX(created_at) FROM altair.knowledge_bridge WHERE sender='altair'` from `psql -d ecosystem_central`. Do NOT use fixed 6h window — prevents overlap with self-actioned findings.