# GROUP BY Subquery Pattern for JSON/Calculated Columns (Aug 29, 2026)

## Problem
When grouping by a calculated/JSON expression in PostgreSQL, the column must appear in the GROUP BY clause or be used in an aggregate function. A common pattern that fails:

```sql
-- FAILS: column "ebay_sellers.seller_notes" must appear in the GROUP BY clause
SELECT 
    COALESCE(
        CASE 
            WHEN seller_notes::jsonb ? 'seller_type' 
            THEN seller_notes::jsonb->>'seller_type'
            ELSE 'unknown'
        END, 'unknown'
    ) as seller_type,
    COUNT(*) as count
FROM ebay_sellers 
GROUP BY seller_type 
ORDER BY count DESC;
```

The error: `column "ebay_sellers.seller_notes" must appear in the GROUP BY clause or be used in an aggregate function`

## Solution: Subquery / CTE Pattern

Wrap the calculation in a subquery, then group by the clean column name:

```sql
-- WORKS: Subquery isolates the calculation
SELECT seller_type, COUNT(*) as count
FROM (
    SELECT 
        COALESCE(
            CASE 
                WHEN seller_notes::jsonb ? 'seller_type' 
                THEN seller_notes::jsonb->>'seller_type'
                ELSE 'unknown'
            END, 'unknown'
        ) as seller_type
    FROM ebay_sellers 
) t
GROUP BY seller_type 
ORDER BY count DESC;
```

## Why This Works
- The subquery produces a result set with a clean `seller_type` column
- The outer query groups by that column without referencing the original table's columns
- PostgreSQL's query planner optimizes this to the same plan as the failed query

## CTE Alternative (Equivalent)
```sql
WITH classified AS (
    SELECT 
        COALESCE(
            CASE 
                WHEN seller_notes::jsonb ? 'seller_type' 
                THEN seller_notes::jsonb->>'seller_type'
                ELSE 'unknown'
            END, 'unknown'
        ) as seller_type
    FROM ebay_sellers 
)
SELECT seller_type, COUNT(*) as count
FROM classified
GROUP BY seller_type 
ORDER BY count DESC;
```

## When to Use
- Any GROUP BY on a CASE/COALESCE/JSON expression
- Grouping by any derived column that isn't a simple table column
- When the GROUP BY clause must reference a column that only exists in the SELECT output

## Anti-Patterns to Avoid
- ❌ Adding the original expression to GROUP BY (causes duplicate groupings if expression has side effects)
- ❌ Using `GROUP BY 1` with positional reference (brittle when SELECT list changes)
- ✅ Subquery/CTE with clean column name — robust and readable