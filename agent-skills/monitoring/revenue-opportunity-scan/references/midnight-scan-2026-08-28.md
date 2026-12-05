# Midnight CT Revenue Scan — Aug 28, 2026 (00:13 CDT)

## Connection used
`PGPASSWORD=Writer2026X psql -h 100.118.53.47 -U memory_writer -d ecosystem_central` (TCP, memory_writer role)

This resolved `ecosystem_central` correctly but yielded **permission denied** (owned by `successbrian`):
- `public.deal_pipeline` → permission denied
- `public.crypto_intel_log` → permission denied
- `public.crypto_scout_runs`, `crypto_projects`, `crypto_project_influencers`, `crypto_influencers` → permission denied
- `public.grading_nodes` → permission denied (owned by `gamma_fleet`)

Accessible with memory_writer:
- `public.marketplace_listings` (36,310 rows)
- `dealsdesk.deal_pipeline` (47 rows)
- `public.grading_queue` (32,406 rows)
- `public.grading_results` (1,474 rows)
- `altair.content_ideas` (6 rows)
- `public.content_ideas` (110 rows, SEO columns all NULL/empty)
- `ecosystem_central.altair.knowledge_bridge` (writable; urgency CHECK = critical|important|routine)
- `people.mlm_affiliations` (people_unified — 16 Sipology rows, all stale June 12)
- `intel.scraps` (1 crypto-related row, collected June 29)

DBs NOT checked this session (per skill canonical map, may contain the "real" tables):
- `altair` database (skill says `altair.altair.mlm_companies` lives here)
- `llm_trainer` database (skill says `llm_trainer.altair.content_ideas` + `llm_trainer.altair.knowledge_bridge` live here)

## Verified working SQL — copy-paste baseline

### marketplace_listings: new listings + flip scores (last 24h)
```sql
-- Count new in 24h
SELECT count(*) FROM public.marketplace_listings
WHERE created_at > now() - interval '24 hours';

-- Recent high-discount STEAL/SNATCH (flip_score is 0-100, NOT a buy-score %)
SELECT id, title, price, flip_score, deal_tier, flip_tier, discount_pct, last_seen
FROM public.marketplace_listings
WHERE deal_tier IN ('STEAL','GREAT_DEAL','SNATCH')
  AND last_seen > now() - interval '24 hours'
ORDER BY last_seen DESC LIMIT 15;

-- Max flip_score ever (confirmed caps at 100, NOT >200)
SELECT id, title, flip_score FROM public.marketplace_listings
WHERE flip_score IS NOT NULL ORDER BY flip_score DESC LIMIT 5;

-- Mispriced GPUs (MI50/V100/A2000)
SELECT id, title, price, flip_score, deal_tier, status, last_seen
FROM public.marketplace_listings
WHERE title ILIKE '%MI50%' OR title ILIKE '%V100%' OR title ILIKE '%A2000%'
ORDER BY last_seen DESC LIMIT 15;
```

### DIDS grading engine (grading_queue / grading_results / grading_nodes)
```sql
-- Queue backlog + status breakdown
SELECT status, count(*) FROM public.grading_queue GROUP BY status ORDER BY count DESC;
-- Result this session: done 26343 / skipped 5571 / graded 491 / completed 1

-- Grading results — last graded + grade distribution (97.5% F)
SELECT max(graded_at), count(*) FROM public.grading_results;
SELECT deal_tier, count(*) FROM public.grading_results GROUP BY deal_tier ORDER BY count DESC;
-- Result: last graded 2026-07-07 (22+ days stale); F 1438 / D 24 / C 10 / A 1 / B 1

-- grading_nodes: permission denied (owned by gamma_fleet) — cannot introspect
```

### dealsdesk.deal_pipeline (legacy CRM — NOT the DIDS pipeline)
```sql
-- Stage breakdown (no "discovered" stage; stages are new/negotiating)
SELECT stage, pipeline_category, count(*) FROM dealsdesk.deal_pipeline GROUP BY stage, pipeline_category;
-- Result: new|flip 40 / negotiating|build_purchase 7

-- Recent (all created Aug 1 — 27 days stale)
SELECT id, name, stage, amount, created_at, updated_at FROM dealsdesk.deal_pipeline ORDER BY updated_at DESC LIMIT 10;
-- NOTE: no dids_score column on this table; no new deals since Aug 1
```

### knowledge_bridge (ecosystem_central.altair — the Meghan/CEO schema I have access to)
```sql
-- Columns: id, sender, target, subject, body, urgency, created_at, read_at
-- CHECK constraint on urgency: only 'critical' | 'important' | 'routine'
-- Inserting 'info' → ERROR: violates check constraint "knowledge_bridge_urgency_check"
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency)
VALUES ('altair','brian','SUBJECT','BODY','important');
```

### content_ideas
```sql
-- altair.content_ideas (hardware_deals focus, 6 fresh rows Aug 14-27)
SELECT id, title, category, priority, status, created_at FROM altair.content_ideas ORDER BY created_at DESC LIMIT 15;

-- public.content_ideas (SEO columns exist but ALL empty — seo_search_volume=0)
SELECT count(*) FROM public.content_ideas WHERE seo_search_volume IS NOT NULL AND seo_search_volume > 0;  -- returns 0
```

### mlm_companies (altair.altair.mlm_companies NOT found in ecosystem_central)
```sql
-- Not present in ecosystem_central (any schema). Closest: people.mlm_affiliations
SELECT id, company, role, is_current, created_at FROM people.mlm_affiliations ORDER BY created_at DESC LIMIT 10;
-- Result: 16 Sipology Instagram follower rows, all is_current=false, June 12
-- Skill says canonical is altair.altair.mlm_companies (DB=altair) — NOT checked this session
```

## Key schema facts discovered this session

| Table | Critical fact |
|---|---|
| `public.marketplace_listings.deal_flags` | **Mixed jsonb types** — some rows are objects `{"graded_by":"..."}`, some are arrays. `jsonb_object_keys()` throws on array rows. The `->>` operator is safe (returns NULL). |
| `public.marketplace_listings.flip_score` | numeric, **caps at 100** (max=100, Supermicro X10DRD-LTP). NOT a buy-score percentage. |
| `ecosystem_central.altair.knowledge_bridge.urgency` | CHECK constraint: `critical` (2030 rows), `important` (5996), `routine` (1726). `'info'`/`'normal'`/`'low'`/`'high'` all REJECTED. |
| `public.grading_results` columns | `graded_at` (NOT `created_at`); `deal_tier`, `grade_confidence`, `grading_method`, `market_value`, `discount_pct`, `comparable_sales` jsonb |
| `dealsdesk.deal_pipeline` | PK is `id` (NOT `deal_id`); has `stage` (new/negotiating), NO `dids_score`, NO `status` enum |
| `crypto_*` tables | All owned by `successbrian` — inaccessible to `memory_writer` role over TCP |

## Findings that contradict the skill's table map
- Skill says `public.deal_pipeline` is the DIDS pipeline with `dids_score`/`status` enum — **inaccessible** (permission denied) via memory_writer; the actually-accessible DIDS engine is `grading_queue`/`grading_results`/`grading_nodes`.
- Skill says `ecosystem_central.public.crypto_intel_log` is accessible — **inaccessible** (owned by successbrian); need successbrian socket auth or role grant.
- Skill says `altair.mlm_companies` canonical = `altair.altair.mlm_companies` (DB=altair) — **not found in ecosystem_central**; not checked in the `altair` database this session.
- Skill says agent-to-agent `knowledge_bridge` = `llm_trainer.altair.knowledge_bridge` — **never checked**; this session pushed to `ecosystem_central.altair.knowledge_bridge` (the Meghan/CEO schema per the skill) and it accepted inserts. If `llm_trainer` is the correct bus, these KBs went to the wrong table.
