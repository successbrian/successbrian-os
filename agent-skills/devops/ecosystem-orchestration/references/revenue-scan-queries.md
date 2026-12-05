# Revenue Scan Queries — 4x Daily (6am, noon, 6pm, midnight CT)

Altair's recurring cron job: scan 5 revenue surfaces and report dollar impact only. This file documents the ACTUAL table schemas and working queries — do NOT assume column names.

## Cron Execution Note

`execute_code` is **blocked in cron mode** (no user to approve). Use `terminal` with `psql` directly. Always run schema discovery (`\d`) before querying — column names differ from what you'd expect.

## Connection String

```
PGPASSWORD=your-password-here psql -h localhost -U altair -d ecosystem_central
```

Use `--no-align --field-separator='|' -t` for parseable output.

---

## 1. marketplace_listings — Flip Score & GPU Deals

**Actual columns** (not buy_score!): `flip_score` (integer), `deal_tier` (text), `discount_pct`, `market_value`, `price`.

### High flip score (>200 doesn't currently exist — max seen is 100)
```sql
SELECT id, title, flip_score, price, market_value, discount_pct, deal_tier, condition, source, created_at::text
FROM public.marketplace_listings
WHERE flip_score > 200
ORDER BY flip_score DESC LIMIT 10;
```

### GPU listings (MI50, V100, A2000, A100, H100, RTX, Tesla, Radeon)
```sql
SELECT id, title, flip_score, price, market_value, discount_pct, deal_tier, condition, source, created_at::text
FROM public.marketplace_listings
WHERE title ~* '(MI50|V100|A2000|A100|H100|RTX|Tesla|Radeon)'
ORDER BY created_at DESC LIMIT 10;
```

### 24h stats
```sql
SELECT COUNT(*) as new_24h, ROUND(AVG(flip_score)::numeric,1) as avg_flip, MAX(flip_score) as max_flip,
       COUNT(*) FILTER (WHERE deal_tier = 'GOD') as god_tier,
       COUNT(*) FILTER (WHERE deal_tier = 'GREAT') as great_tier
FROM public.marketplace_listings
WHERE created_at > NOW() - INTERVAL '24 hours';
```

**Schema pitfalls:**
- `flip_score` not `buy_score` (integer, 0-100). **DEPRECATED Aug 10, 2026** — stopped populating (1360 rows ever scored, max 100, last scored 2026-08-10 05:10). New listings all carry `flip_score = 0`. **Use `deal_tier` as the primary signal now.**
- `deal_tier` is the LIVE grading signal (54 Insane + 39 Steal + 2 SNATCH + 3 DROPPED in last 24h). Values seen: 'Insane', 'Steal', 'STEAL', 'SNATCH', 'Excellent Deal', 'Good Deal', 'Good', 'Deal', 'Fair', 'Non-Tech', 'DROPPED', 'Dropped', 'A', 'B', 'C', 'D'. High-value flips key on `deal_tier IN ('Insane','Steal','STEAL','SNATCH')`.
- `price` and `market_value` are `numeric(10,2)` — can be 0.00 for unscraped
- eBay typo sniper catches car parts with "A2000" in part number — false positives in GPU search
- `deal_score` is text (not the score you want — use `flip_score`)

---

## 2. deal_pipeline — DIDS Scoring & Discovery Flow

**Actual columns:** `deal_id` (uuid), `status` (deal_status enum), `tier`, `dids_score` (numeric 8,4), `acquisition_cost`, `estimated_resale`.

### DIDS engine status: COLUMN EXISTS and works for GRADED, but DISCOVERED stuck at -1
```sql
SELECT COUNT(*) FILTER (WHERE dids_score = -1) as unscored,
       COUNT(*) FILTER (WHERE dids_score > 0) as scored,
       COUNT(*) FILTER (WHERE dids_score = 0) as zero_score,
       MAX(dids_score) as max_score
FROM public.deal_pipeline;
```

### Newly DISCOVERED deals
```sql
SELECT deal_id, title, status, tier, dids_score, acquisition_cost, estimated_resale, created_at::text
FROM public.deal_pipeline
WHERE status = 'DISCOVERED'
ORDER BY created_at DESC LIMIT 10;
```

### Stage breakdown
```sql
SELECT status, COUNT(*), MAX(created_at)::text as newest
FROM public.deal_pipeline GROUP BY status ORDER BY count DESC;
```

### Tier breakdown
```sql
SELECT tier, COUNT(*) FROM public.deal_pipeline GROUP BY tier ORDER BY count DESC;
```

**Schema pitfalls:**
- `dids_score` is `numeric(8,4)` not integer. -1 means unscored. Max seen: 618.01
- `status` is a custom enum `deal_status`, not text. Values: 'DISCOVERED', 'GRADED'
- `tier` values: 'NON-HW', 'Steal', 'TIER_3', 'Insane', 'TIER_2', 'Deal', 'TIER_1', 'Fair'
- 4,694 of 7,017 deals are NON-HW tier — junk filtering needed
- DIDS engine IS wired (column exists since schema creation). DISCOVERED pipeline was frozen Jul 26–Aug 9, 2026 but revived Aug 10+ — check `MAX(created_at)` for current status.

---

## 3. crypto_intel_log — Scam Alerts & Project Launches

**Actual columns:** `intel_type` (not alert_type), `severity` (not urgency), `project_name`, `influencer_name`, `summary`.

### Recent intel (7 days)
```sql
SELECT id, project_name, influencer_name, intel_type, severity, summary, discovered_at::text
FROM public.crypto_intel_log
WHERE discovered_at > NOW() - INTERVAL '7 days'
ORDER BY discovered_at DESC LIMIT 15;
```

### 24h stats
```sql
SELECT COUNT(*) as new_24h, COUNT(*) FILTER (WHERE severity = 'HIGH' OR severity = 'CRITICAL') as high_sev
FROM public.crypto_intel_log
WHERE discovered_at > NOW() - INTERVAL '24 hours';
```

**Schema pitfalls:**
- `intel_type` not `alert_type`; `severity` not `urgency`
- Current data: all 'info' severity, last entries Aug 8, 2026 (Solana/BNB seeding)
- seeder runs but no new intel flowing — may need pipeline check

---

## 4. MLM Companies — TABLE DOES NOT EXIST

`altair.mlm_companies` does not exist anywhere in `ecosystem_central`. MLM intelligence lives in:
- `altair.content_ideas` — has MLM competitor review content (LifeVantage, Isagenix, Plexus, USANA)
- Category filter: `WHERE category IN ('competitor_review', 'industry_analysis')`

If MLM company tracking is needed, create the table. Until then, skip this scan target.

---

## 5. Content & Keywords — Two Separate Surfaces

### Keywords: blog_manager.keywords (currently EMPTY)
```sql
-- Schema: keyword, volume (not search_volume), difficulty, cpc, competition, intent
SELECT keyword, volume, difficulty, intent, created_at::text
FROM blog_manager.keywords
WHERE volume > 1000 ORDER BY volume DESC LIMIT 10;

SELECT COUNT(*) as total, COUNT(*) FILTER (WHERE volume > 1000) as high_vol,
       COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '24 hours') as new_24h
FROM blog_manager.keywords;
```

### Content ideas: altair.content_ideas (23 total, MLM reviews)
```sql
SELECT id, title, category, priority, status, created_at::text
FROM altair.content_ideas
WHERE created_at > NOW() - INTERVAL '7 days'
ORDER BY created_at DESC LIMIT 10;

SELECT COUNT(*) as total, COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '24 hours') as new_24h
FROM altair.content_ideas;
```

**Schema pitfalls:**
- `blog_manager.keywords.volume` — NOT `search_volume`
- `altair.content_ideas` has `category`, `priority`, `status` — NOT keyword-focused; it's a content brief table
- Other keyword tables exist with real data — `blog_manager.keywords` is empty but these are NOT:

### Alternate keyword table: public.keyword_inventory (15K+ phrases — THE PRIMARY SOURCE)
```sql
-- Columns: phrase (not keyword), estimated_volume (text, not integer!), opportunity_score, competition_score, status, discovered_at
-- Status values: 'winning', 'discovered'
-- opportunity_score is numeric(5,2) — 95.00 is max seen
SELECT phrase, estimated_volume, competition_score, opportunity_score, status, discovered_at::text
FROM public.keyword_inventory
WHERE opportunity_score > 50
ORDER BY opportunity_score DESC LIMIT 10;

SELECT COUNT(*) as total, COUNT(*) FILTER (WHERE status='winning') as winning,
       COUNT(*) FILTER (WHERE discovered_at > NOW() - INTERVAL '24 hours') as new_24h
FROM public.keyword_inventory;
```

### Alternate keyword table: public.blog_keywords (75 entries)
```sql
-- Columns: keyword_phrase (not keyword), monthly_volume_estimate, difficulty_estimate, content_type, status
SELECT keyword_phrase, monthly_volume_estimate, difficulty_estimate, content_type, status, created_at::text
FROM public.blog_keywords
WHERE monthly_volume_estimate > 1000
ORDER BY monthly_volume_estimate DESC LIMIT 10;
```

### Alternate keyword table: public.seo_keyword_targets (672 entries)
```sql
-- Columns: keyword_phrase, monthly_search_volume, difficulty_score, target_page_type, content_status
SELECT keyword_phrase, monthly_search_volume, difficulty_score, target_page_type, content_status, created_at::text
FROM public.seo_keyword_targets
WHERE monthly_search_volume > 1000
ORDER BY monthly_search_volume DESC LIMIT 10;
```

---

## 6. knowledge_bridge — Recent Alerts (bonus, always check)

```sql
SELECT id, sender, target, subject, substring(body, 1, 100) as snippet, urgency, created_at::text
FROM altair.knowledge_bridge
WHERE created_at > NOW() - INTERVAL '6 hours'
ORDER BY created_at DESC LIMIT 15;
```

**Schema pitfalls:**
- No `message_type` column. Use `sender`, `target`, `subject`, `urgency`
- `urgency` values: 'routine', 'important', 'critical'
- Lyra and enrichment-monolith post here — this is where real-time alerts appear

---

## 7. autonomous_huddle_schedule — Huddle Status

```sql
SELECT left_agent, right_agent, last_run_at::text, next_run_at::text, enabled
FROM public.autonomous_huddle_schedule
ORDER BY last_run_at DESC NULLS LAST;
```

**Schema pitfalls:**
- No `run_count` column. Use `last_run_at` to determine if huddles are firing
- 6 huddles on Crew 2 days (Mon/Tue/Thu/Fri) at 9am, Vera at 7:30am daily

---

## Output Format

Brian wants: brief, dollar-impact only, no walls of text. Format each finding as:
- What changed
- $ estimate
- Action needed

Use `[SILENT]` only when genuinely nothing new across ALL surfaces.

---

## 8. knowledge_bridge Push — Post-Scan Broadcast

After each scan, push significant findings to `altair.knowledge_bridge` so downstream agents (Lyra, Meghan, autonomous huddles) see them. Only push CHANGES — don't re-broadcast stale state.

### INSERT pattern (psql heredoc for multi-row)
```sql
INSERT INTO altair.knowledge_bridge (sender, target, subject, body, urgency, created_at)
VALUES 
('altair', 'all', 'Subject line — emoji prefix for scan type', 
 'Body: what changed, $ estimate, action needed. Keep under 500 chars.', 
 'important', NOW());
```

### Urgency rules
- `critical` — revenue pipeline BLOCKED (MSV stuck, DeepSeek 402, gateway cascade)
- `important` — new opportunities or degraded state (new deals, scoring broken, keywords stale)
- `routine` — informational only (huddle status, metrics within normal range)

### Target rules
- `all` — fleet-wide relevance (new deals, GPU arbitrage, keyword opportunities)
- `lyra` — infrastructure alerts only (services down, watchdog findings)
- `meghan-alpha` / `autonomous-huddle` — enrichment pipeline intelligence (MSV status, cycle metrics)
- `altair` — self-notes for next scan cycle (trends to watch)
