# Keyword Phrase Matching Techniques — SBOS Blogging Integration

**Date:** 2026-09-20 | **Author:** Altair | **Status:** Confirmed working

## Problem Statement

Keyword research (keyword_inventory) was completely disconnected from content planning (blog_keywords):
- 0/15,145 keyword_inventory rows had blog_id populated
- 0 overlapping phrases between keyword_inventory and blog_keywords

## Phrase Format Analysis

| source | Sample phrase | Format |
|---|---|---|
| keyword_inventory | `moremito pay plan review` | lowercase, abbreviated |
| blog_keywords | `MoreMito compensation plan review` | title-case, extended |

## Matching Strategy Hierarchy

**Try in order until you get matches:**

### 1. Exact match (no normalization)
```sql
UPDATE public.keyword_inventory ki
SET blog_id = bk.blog_id
FROM public.blog_keywords bk
WHERE ki.phrase = bk.keyword_phrase
  AND ki.blog_id IS NULL;
```
**Result:** 11 rows matched

### 2. Case-insensitive exact match
```sql
UPDATE public.keyword_inventory ki
SET blog_id = bk.blog_id
FROM public.blog_keywords bk
WHERE lower(ki.phrase) = lower(bk.keyword_phrase)
  AND ki.blog_id IS NULL;
```
**Result:** Same 11 rows (no additional matches)

### 3. Substring match (use cautiously - produces false positives)
```sql
UPDATE public.keyword_inventory ki
SET blog_id = bk.blog_id
FROM public.blog_keywords bk
WHERE ki.phrase ILIKE '%' || bk.keyword_phrase || '%'
  AND ki.blog_id IS NULL;
```
**Result:** 13 rows (includes 2 extras via substring partial matches)

## Results Summary

- Total matched after exact + case-insensitive: **11 rows**
- Coverage: 11/15,145 = **0.07%**
- Breakdown by blog:
  - Blog 1 (MoreMito): 7 keywords
  - Blog 2 (LifeVantage): 1 keyword
  - Blog 3 (Plexus): 1 keyword
  - Blog 4 (Isagenix): 1 keyword
  - Blog 6 (USANA): 1 keyword

## Recommendation for Future Integration

The thin match rate indicates different keyword universes. Future efforts should:
1. Standardize phrase generation at source (keyword_engine.py) to match blog_keywords format
2. Add explicit alias/lookup table for known phrase variations
3. Consider NLP semantic matching instead of literal phrase matching
4. Seed new keywords directly into blog_keywords instead of keyword_inventory

## Verification Query

```sql
SELECT 
    COUNT(*) AS total_inventory,
    COUNT(blog_id) AS with_blog_id
FROM public.keyword_inventory;

SELECT 
    COUNT(*) AS linked_keywords
FROM public.keyword_inventory ki
JOIN public.blog_keywords bk ON ki.phrase = bk.keyword_phrase
WHERE ki.blog_id IS NOT NULL;
```