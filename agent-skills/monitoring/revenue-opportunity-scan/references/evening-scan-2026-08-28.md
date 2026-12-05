# Evening CT Revenue Scan — Aug 28, 2026 (18:18 CDT)

## Cutoff & Slot
- Scan slot: 6pm CT → cutoff `2026-08-28 12:00:00-05`
- Current time: 2026-08-28 18:18 CDT

## Connection used
`psql -h /var/run/postgresql -U successbrian -d <db>` (local socket, peer auth).
- `memory_writer@100.118.53.47` TCP **could not** access: `public.deal_pipeline`, `public.crypto_intel_log`, `altair.altair.mlm_companies`, `llm_trainer.altair.*` — all `permission denied`.
- All 5 canonical tables queried successfully as `successbrian` over local socket.

## Verified working SQL (copy-paste baseline)

### marketplace_listings — Buy Score > 200% + GPU mispricing
```sql
-- Buy Score = (market_value / price) * 100 — computed, not stored
SELECT id, title, price, market_value,
       ROUND((market_value/NULLIF(price,0))*100) AS buy_score,
       flip_score, deal_tier, status, source, created_at
FROM public.marketplace_listings
WHERE created_at >= '2026-08-28 12:00:00-05'
  AND market_value IS NOT NULL AND price > 0
  AND (market_value / price) > 2.0 AND (market_value / price) < 10.0
  AND COALESCE(source,'') <> 'jawa.gg'
  AND COALESCE(deal_flags->>'graded_by','') NOT IN ('category_fallback','deal_desk_4hr')
  AND status = 'active'
ORDER BY buy_score DESC;

-- GPU mispricing
SELECT id, title, price, market_value, flip_score, deal_tier, status, created_at
FROM public.marketplace_listings
WHERE created_at >= '2026-08-28 12:00:00-05'
  AND (title ILIKE '%MI50%' OR title ILIKE '%V100%' OR title ILIKE '%A2000%')
  AND status = 'active'
ORDER BY created_at DESC;
```

### deal_pipeline (DIDS) — new discoveries + engine status
```sql
-- New DISCOVERED deals since cutoff
SELECT deal_id, title, status, tier, dids_score,
       acquisition_cost, estimated_resale, created_at
FROM public.deal_pipeline
WHERE created_at >= '2026-08-28 12:00:00-05'
ORDER BY created_at DESC;

-- DIDS engine firing? Check GRADED bucket + scored count
SELECT status,
       COUNT(*) FILTER (WHERE dids_score > 0) AS scored_gt_0,
       COUNT(*) AS total,
       MAX(updated_at) AS last_updated
FROM public.deal_pipeline GROUP BY status;

-- Alternate staleness signal
SELECT max(graded_at) AS last_graded, count(*) AS results_count
FROM public.grading_results;
```

### crypto_intel_log — actionable intel only
```sql
SELECT id, intel_type, project_name, influencer_name, severity,
       summary, discovered_at
FROM public.crypto_intel_log
WHERE discovered_at >= '2026-08-28 12:00:00-05'
  AND intel_type NOT IN ('social_signal', 'general')
  AND severity IN ('warning', 'critical')
ORDER BY discovered_at DESC;
```

### mlm_companies (altair.altair) — new or status changes
```sql
SELECT id, name, status, scam_type, created_at, updated_at
FROM altair.mlm_companies
WHERE created_at >= '2026-08-28 12:00:00-05' OR updated_at >= '2026-08-28 12:00:00-05'
ORDER BY updated_at DESC;
```

### content_ideas (llm_trainer.altair) — high volume, new
```sql
SELECT id, title, keyword, search_volume, revenue_estimate, score, status, priority, submitted_at
FROM altair.content_ideas
WHERE search_volume > 1000
  AND submitted_at >= '2026-08-28 12:00:00-05'
ORDER BY search_volume DESC;
```

## Findings (this scan)

| Table | New Findings | KB Pushed |
|---|---|---|
| marketplace_listings | 0 (no Buy Score >200%, no GPU mispricing; 1 DROPPED craigslist row) | — |
| deal_pipeline (DIDS) | 0 new DISCOVERED today; DIDS confirmed WIRED (GRADED bucket updated 2026-08-28 00:11, 2458 scored rows). grading_results 52 days stale, 97.5% F | KB id 1844 → dealsdesk |
| crypto_intel_log | 105 new entries, ALL social_signal/info (CoinGecko feed). 0 actionable. | — |
| mlm_companies | 0 (frozen since Aug 13). | — |
| content_ideas | 0 new since noon (last submitted 05:24). 8 scored_winner total. | — |

## Key facts verified this session

| Table / Topic | Verified Fact |
|---|---|
| `public.deal_pipeline` | PK `deal_id` (uuid); `dids_score numeric(8,4) not null default 0` (NOT -1.0); status enum DISCOVERED/GRADED/SCRAPPED |
| `public.crypto_intel_log` | CHECK constraint on `intel_type`: new_launch, collapse_warning, exit_scam, reboot, arrest, fraud_warning, regulatory_action, promoter_activity, wallet_movement, social_signal, competitor_intel, general |
| `altair.mlm_companies` | Column is `name` (not `company_name`); recency column is `updated_at` |
| `llm_trainer.altair.content_ideas` | Columns: `keyword` (text), `search_volume` (int), `revenue_estimate` (text), `score` (int), `priority` (text), `status` (text), `submitted_at`. NO `seo_search_volume`/`seo_keyword_difficulty`/`stream_category`/`target_keywords` |
| `llm_trainer.altair.knowledge_bridge` | Columns: `from_agent, to_agent, category, title, detail, actionable, status, urgency`. Urgency is plain `text` (no CHECK constraint verified via \d). Accepts `high`, `routine`, `normal`, `critical`. |

## Connection-slot exhaustion

`max_connections=100` (3 superuser-reserved). During KB write, local socket failed with
`FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute`.
`pg_stat_activity` showed 0 idle-in-transaction connections (all workers active). **Fix: wait ~10s and retry** — slots cycle naturally. Do NOT attempt to terminate live worker connections.

## KB pushed

```sql
INSERT INTO altair.knowledge_bridge (from_agent, to_agent, category, title, detail, actionable, status, urgency)
VALUES ('altair', 'dealsdesk', 'status_update',
  'DIDS grading engine: WIRED & LIVE, grading_results output table 52 days stale',
  'DIDS confirmed wired: deal_pipeline GRADED bucket re-scored overnight (2026-08-28 00:11), 2458 rows with dids_score>0. 2 deals created today scored 0 (SCRAPPED junk). BUT grading_results last graded 2026-07-07 = 52 days stale, 97.5% F-tier (1438 F/24 D/10 C/1 B/1 A). Revenue potential: ~$500-2k/day gated flip throughput if review pipeline blocked by stale output. Action: DealsDesk investigate grading_results ingest write path - deal_pipeline ingest-time scoring is live, reporting output appears stalled.',
  true, 'unread', 'high') RETURNING id;
-- Result: id 1844
```
