# Blog Ideation Synergy — keyword_inventory ↔ blog_ideas

**Date:** 2026-09-20 | **Author:** Altair | **Status:** Pending implementation

## Problem

`blog_ideation.py` generates keywords into `public.keyword_inventory` (standalone) and `public.blog_keywords` (per-blog). The two tables are never reconciled — `keyword_inventory` has no `blog_id` set by `keyword_engine.py`, and `blog_ideation.py` does not check `keyword_inventory` before creating new entries.

## Duplicate Risk

`save_ideas()` checks `existing_kws` (from `blog_keywords`) and `existing_slugs` (from `blog_content_plan`) but NOT `keyword_inventory`. If a keyword already exists in `keyword_inventory` under a different `blog_id`, it gets a second entry with a different blog_id — orphaned data.

## Recommended Fix for blog_ideation.py

Add a check in `save_ideas()` before INSERT:

```python
def get_existing_inventory_phrases(blog_id):
    """Get phrases already in keyword_inventory for this blog."""
    result = pg(f"""
        SELECT phrase FROM public.keyword_inventory
        WHERE blog_id = {blog_id}
    """)
    if not result:
        return set()
    return {r[0].lower() for r in csv.reader(io.StringIO(result)) if r}

# In save_ideas(), before INSERT:
existing_inventory = get_existing_inventory_phrases(blog_id)
if kw.lower() in existing_kws or slug.lower() in existing_slugs or kw.lower() in existing_inventory:
    continue
```

## SBOS Opportunity Score Integration

After keyword_inventory.blog_id is populated, SBOS can read opportunity scores:

```sql
-- Top opportunities per blog
SELECT 
    b.name AS blog,
    ki.phrase AS keyword,
    ki.opportunity_score,
    ki.status
FROM public.keyword_inventory ki
JOIN public.blog_ideas b ON ki.blog_id = b.id
WHERE ki.opportunity_score >= 2.0
ORDER BY ki.opportunity_score DESC;
```

## Content Decision Tracking

`successbrian_os.content_decisions` records publish/draft/skip decisions per keyword:

```sql
-- Decisions awaiting review
SELECT cd.*, ki.phrase
FROM successbrian_os.content_decisions cd
JOIN public.keyword_inventory ki ON cd.keyword_inventory_id = ki.id
WHERE cd.action_taken = FALSE;
```

## Integration Boundary

- blog_manager owns content generation (blog_ideas/keywords/plan/drafts)
- SBOS owns orchestration (blog_state/priority_actions/decisions)
- keyword_inventory is shared infrastructure
- blog_ideation.py should NOT bypass Brian's review gate