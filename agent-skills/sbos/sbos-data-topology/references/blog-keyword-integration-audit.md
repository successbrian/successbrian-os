# SBOS ↔ Blogging Integration Audit — Key Findings

**Date:** 2026-09-20 | **Auditor:** Altair | **DB:** ecosystem_central
**Principle:** Blog_manager = content engine; SBOS = orchestration/decisions only.

## Critical Data Gaps (verified live, read-only)

### Gap 1: keyword_inventory has zero blog_id population
- 0 / 15,145 rows have `blog_id` set despite FK → `blog_ideas(id)` existing in schema
- `keyword_engine.py` never sets `blog_id`; `blog_ideation.py` never references `keyword_inventory`
- **Fix (P0, safe):** `UPDATE public.keyword_inventory ki SET blog_id = bk.blog_id FROM public.blog_keywords bk WHERE bk.keyword_phrase = ki.phrase AND ki.blog_id IS NULL;`
- **Verification:** `SELECT COUNT(*) FROM keyword_inventory WHERE blog_id IS NOT NULL;` → should be > 0

### Gap 2: keyword_inventory ↔ blog_keywords share zero data
- Cross-check query returns 0 overlapping phrases
- They are completely separate keyword universes — keyword research is orphaned from content planning
- blog_keywords (98 rows) ↔ keyword_inventory (15,145 rows): no bridge

### Gap 3: blog_state does not link to blog_ideas
- `blog_state.blog_id` is its own ID space (~787-870), NOT `blog_ideas.id` (1-6)
- `blog_state.blog_idea_id` is NULL for all 76 rows — this column exists but is never populated
- Fuzzy match required; HIGH risk to populate (names don't align 1:1)

### Gap 4: blog_content_plan coverage is lopsided
- 8 rows total: 7 for blog_id=1, 1 for blog_id=2, zero for blogs 3-6
- Yet all 6 blog_ideas have keywords in blog_keywords — only blog 1 has a content plan

### Gap 5: 60/30/10 keyword mix is broken (namespace collision)
- `keyword_inventory.content_type` and `blog_keywords.content_type` mean DIFFERENT things
- keyword_inventory.content_type = search intent taxonomy (comp_plan, alternative, broad_authority, etc.)
- blog_keywords.content_type = blog post format (review_post, comparison_post, pricing_post, etc.)
- Current distribution: commercial=13,925 (92%), brand_intercept=131 (0.9%) — target was 60/30/10
- Root cause: `seo_strategy.py --categorize` sets intent_category but conflates content_type patterns
- **Fix:** Add separate `content_format` column to keyword_inventory for post format; keep `content_type` for intent taxonomy OR rename to `search_intent`

### Gap 6: blog_state has 14 unverified ad-hoc columns (all NULL/default)
- keyword_count=0, winning_keyword_count=0, content_type=NULL, blog_idea_id=NULL, idea_status=NULL, opportunity_score=NULL, seo_audit_status='pending', keyword_idea_candidate=false
- None are populated by any script — added by prior ad hoc DB changes
- These should be replaced by the `blog_keyword_dashboard` view (see below)

## Key Data Relationships

| Source | Rows | Destination | Rows | Link |
|---|---|---|---|---|
| keyword_inventory | 15,145 | blog_ideas | 6 | blog_id (NULL for all) |
| blog_keywords | 98 | blog_ideas | 6 | blog_id (all valid) |
| blog_content_plan | 8 | blog_ideas | 6 | blog_id (only blogs 1-2) |
| blog_state | 76 | blog_ideas | 6 | blog_idea_id (NULL for all) |
| keyword_inventory | 15,145 | competitor_profiles | 84 | competitor_id (populated) |
| blog_keywords | 98 | keyword_inventory | 15,145 | phrase match (0 overlap) |

## Opportunity Score Distribution (verified)

| Score | Count | Meaning |
|---|---|---|
| NULL | 34 | Never scored |
| 0.33 | 14,557 | Default from unvalidated SERP |
| 0.50 | 1 | Minimal |
| 0.75 | 6 | Low |
| 1.00 | 514 | Threshold |
| 1.50 | 17 | Good |
| 2.50 | 5 | Strong |
| 95.00 | 5 | Anomalous (validate) |

## Recommended Views & Functions (additive only)

### View: successbrian_os.blog_keyword_dashboard
Replaces scattered ad-hoc columns on blog_state with a proper join. Replaces Gap 6.

### Function: successbrian_os.fn_sync_blog_state_keywords()
Refreshes keyword-related columns on blog_state. Depends on Gap 3 being resolved first.

### Table: successbrian_os.content_decisions
SBOS-owned decision ledger for publish/draft/skip/kill decisions on keywords.

## Verification Queries (run before/after any changes)

```sql
-- Pre-change baselines
SELECT COUNT(*) AS total, COUNT(blog_id) AS with_blog FROM public.keyword_inventory;
-- Expected: 15145 | 0 (before fix)

SELECT COUNT(*) AS overlap FROM public.keyword_inventory ki
WHERE EXISTS (SELECT 1 FROM public.blog_keywords bk WHERE bk.keyword_phrase = ki.phrase);
-- Expected: 0 (before fix)

SELECT COUNT(*) AS total, COUNT(blog_idea_id) AS linked FROM successbrian_os.blog_state;
-- Expected: 76 | 0

-- Post-fix verification
SELECT COUNT(*) FROM public.keyword_inventory WHERE blog_id IS NOT NULL;
SELECT * FROM successbrian_os.blog_keyword_dashboard LIMIT 1;
```

## Risk Summary

| Change | Risk Level | Reason |
|---|---|---|
| Backfill keyword_inventory.blog_id | LOW | Additive UPDATE, no data loss |
| Create blog_keyword_dashboard view | LOW | Read-only view |
| Populate blog_state.blog_idea_id | HIGH | Fuzzy matching uncertainty |
| Create content_decisions table | LOW | New table, additive |
| Fix content_type namespace | MEDIUM | Requires schema + code changes |
| sbos_blog_module_sync.py DELETE | HIGH | Line 180 deletes all blog_state before re-import |
