# Revenue Scan — Sep 19 2026 06:00 CDT (Evening Cron)

**KB push target used:** `ecosystem_central.public.knowledge_bridge` (cols: source_agent, target_agent, message, urgency). 7 inserts via `psql -c`. Simple messages work via -c; use `psql -f` with `$BODY$` for content with commas.

**Verified table locations this session:**

| Scan target | Location | Verified by |
|---|---|---|
| marketplace_listings | `ecosystem_central.public.marketplace_listings` | d + SELECT |
| deal_pipeline | `ecosystem_central.public.deal_pipeline` | d + SELECT |
| crypto_intel_log | `ecosystem_central.public.crypto_intel_log` | d + SELECT |
| mlm_companies | `altair.mlm_companies` (DB=altair, schema=altair) | d from altair DB |
| content_ideas | `ecosystem_central.public.content_ideas` (NO seo_* cols) | d + SELECT |
| knowledge_bridge (KB push) | `ecosystem_central.public.knowledge_bridge` | d + INSERT |

**Connection:** `psql -h /var/run/postgresql -U successbrian -d <db>` (local socket). No password.

---

## Verified Working Queries

### Marketplace — new listings today + high-discount
```sql
-- New listings today (Sep 19)
SELECT id, title, price, market_value, discount_pct, category, subcategory, status, created_at
FROM marketplace_listings
WHERE created_at > '2026-09-19 00:00:00'::timestamptz AND status = 'active'
ORDER BY created_at DESC;

-- High-discount listings (sorted by discount)
SELECT id, title, price, market_value, discount_pct, flip_score, flip_tier, status, created_at
FROM marketplace_listings
WHERE created_at > '2026-09-18'::timestamptz
ORDER BY discount_pct DESC
LIMIT 10;

-- GPU listings (RTX A2000, Tesla M40, etc.) — watch for accessories
SELECT id, title, price, market_value, flip_score, status, created_at
FROM marketplace_listings
WHERE title ILIKE '%RTX A2000%' OR title ILIKE '%Tesla M40%' OR title ILIKE '%V100%'
ORDER BY created_at DESC
LIMIT 10;

-- Buy Score >200% (computed, NOT stored)
SELECT id, title, price, market_value, ROUND((market_value/NULLIF(price,0))*100) AS buy_score
FROM marketplace_listings
WHERE market_value/price > 2.0 AND status = 'active';
```

### Deal Pipeline (DIDS)
```sql
-- New deals since last scan
SELECT * FROM deal_pipeline WHERE created_at > '2026-09-18'::timestamptz ORDER BY created_at DESC;

-- DIDS engine status
SELECT status, COUNT(*) FROM deal_pipeline GROUP BY status;
SELECT tier, COUNT(*) FROM deal_pipeline GROUP BY tier;
SELECT MIN(created_at), MAX(created_at) FROM deal_pipeline;
```

### Crypto Intel
```sql
-- New actionable intel (exclude social_signal/info noise)
SELECT * FROM crypto_intel_log
WHERE discovered_at > '<cutoff>' AND intel_type IN ('scam_alert', 'project_launch', 'promoter_activity')
ORDER BY discovered_at DESC;

-- All new entries (include for volume)
SELECT * FROM crypto_intel_log WHERE discovered_at > '<cutoff>' ORDER BY discovered_at DESC;
```

### MLM Companies
```sql
-- New or changed (DB=altair!)
SELECT * FROM altair.mlm_companies WHERE updated_at > '2026-09-01'::timestamptz ORDER BY updated_at DESC;
SELECT COUNT(*) as total, COUNT(*) FILTER (WHERE status = 'active') as active, COUNT(*) FILTER (WHERE created_at > '<cutoff>') as new_today FROM altair.mlm_companies;
```

### Content Ideas
```sql
-- Ready/active content
SELECT * FROM content_ideas WHERE status IN ('suggested','approved','in_progress') ORDER BY suggested_at DESC LIMIT 15;

-- High-volume keywords (note: NO seo_search_volume column exists)
SELECT id, title, priority, status, lifecycle_stage, suggested_at FROM content_ideas WHERE lifecycle_stage != 'rejected' ORDER BY suggested_at DESC LIMIT 20;
```

### KB Push (7 messages this session)
```sql
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES ('altair', 'all', '[NEW DEAL] X99 PR8 MB GRADED Insane dids 179.20 acq $63.77 est $114.28 77% margin. Action: evaluate flip.', 'high', now());
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES ('altair', 'all', '[NEW LISTING] Dell R640 Server $369 market $541.60 32% discount STEAL tier AI-parsed vector_db. Action: assess acq cost.', 'high', now());
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES ('altair', 'all', '[DIDS ENGINE] Operational 3491 GRADED. New X99 scored 179.20 today. Engine healthy.', 'medium', now());
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES ('altair', 'all', '[RTX A2000] Listing $499.99/$724.99 31% discount STEAL tier but flip_score=0 unscored. Action: run DIDS on it.', 'medium', now());
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES ('altair', 'all', '[MLM STALE] altair.mlm_companies last update Aug 13 - 37 days stale. No new companies. Action: investigate scraper.', 'medium', now());
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES ('altair', 'all', '[CONTENT] 0 approved/scheduled/published content_ideas. Pipeline frozen. Action: unblock.', 'high', now());
INSERT INTO knowledge_bridge (source_agent, target_agent, message, urgency, created_at)
VALUES ('altair', 'all', '[CRYPTO] 0 actionable intel since Sep 18 17:17. All CoinGecko trending noise. No scams launches influencer moves.', 'low', now());
```

---

## Findings Summary
- **1 new deal**: X99 PR8 MB GRADED Insane dids 179.20, 77% margin (~$50 flip)
- **1 new listing**: Dell R640 Server STEAL tier, 32% discount, AI-parsed (~$172 margin)
- **RTX A2000 STEAL listings**: 4 entries, all flip_score=0, 31% discount — need DIDS
- **DIDS**: Operational (3,491 GRADED)
- **MLM**: Stale 37 days
- **Content**: 0 approved/scheduled — frozen
- **Crypto**: 0 actionable
- **Net dollar impact**: ~$447 pipeline value available
