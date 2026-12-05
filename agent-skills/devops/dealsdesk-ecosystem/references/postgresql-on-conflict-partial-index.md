# PostgreSQL ON CONFLICT + Partial Index Trap

**Date:** Aug 5, 2026  
**Root cause:** `dealsdesk_agent.py` marketplace_listings INSERT failing with two errors

## Error 1: Partial Unique Index + Missing WHERE Predicate

**Symptom:** `there is no unique or exclusion constraint matching the ON CONFLICT specification`

**Root cause:** `marketplace_listings` has a **partial** unique index:
```sql
CREATE UNIQUE INDEX idx_marketplace_listings_source_url
ON public.marketplace_listings USING btree (source, url)
WHERE ((url IS NOT NULL) AND (url <> ''::text));
```

The `ON CONFLICT` clause was missing the index predicate:
```python
# ❌ BROKEN — no unique constraint matches without the WHERE:
ON CONFLICT (source, url) DO UPDATE SET ...

# ✅ FIXED — must include the partial index predicate:
ON CONFLICT (source, url) WHERE url IS NOT NULL AND url <> '' DO UPDATE SET ...
```

**Fix location:** `/home/dealsdesk/dealsdesk_agent.py` line 266

## Error 2: Placeholder/Param Count Mismatch

**Symptom:** `not all arguments converted during string formatting`

**Root cause:** The INSERT had 11 `%s` placeholders but the params tuple had 12 values. An orphan `f"p{priority}"` was left over from a removed column.

```python
# ❌ BROKEN — 12 params, 11 placeholders:
pg_execute("""
    INSERT INTO marketplace_listings (...) VALUES (%s, %s, %s, ...)  -- 11 total
""", (
    "eBay", source_id, title, price, url, condition,
    market_value, discount, tier, find.get("item", "General"),
    f"p{priority}",   # ← ORPHAN — no matching %s!
    deal_score,
))

# ✅ FIXED — remove orphan param:
""", (
    "eBay", source_id, title, price, url, condition,
    market_value, discount, tier, find.get("item", "General"),
    deal_score,        # ← now 11 params matching 11 placeholders
))
```

**Fix location:** `/home/dealsdesk/dealsdesk_agent.py` line 287

## Diagnostic Pattern

When psycopg2 raises "not all arguments converted during string formatting":
1. Count `%s` placeholders in the SQL string
2. Count values in the params tuple
3. They must match exactly
4. Check for orphan params from removed columns

When PostgreSQL raises "no unique or exclusion constraint matching the ON CONFLICT specification":
1. Check `\d <table>` for unique indexes
2. If `WHERE` clause exists on the index → it's a **partial** unique index
3. The `ON CONFLICT` must include the same `WHERE` predicate
4. Run `SELECT indexname, indexdef FROM pg_indexes WHERE tablename = '<table>' AND indexname LIKE '%unique%'` to verify

## Related Tables

| Table | Unique Constraint | Type |
|-------|------------------|------|
| `marketplace_listings` | `(source, url) WHERE url IS NOT NULL AND url <> ''` | Partial |
| `deal_pipeline` | `(source_platform, external_listing_id)` | Full |
