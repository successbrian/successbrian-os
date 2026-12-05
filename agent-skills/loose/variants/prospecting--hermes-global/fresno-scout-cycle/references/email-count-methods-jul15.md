# Email Count Methods — Fresno Verified Patterns

## Jul 14-15, 2026 Discovery

Different query patterns yield different email counts for the Fresno pipeline:

| Method | Result | Explanation |
|--------|--------|-------------|
| JOIN to `people.emails` | 64-82 | Only counts leads where email was explicitly scraped/searched |
| `primary_email` count | 1,668 | All leads with any email in the main people table |

## Working Query (Verified Jul 15)

```sql
-- Use primary_email for comprehensive count (avoids timeout)
SELECT COUNT(DISTINCT p.id)
FROM people.people p
JOIN people.pipelines pl ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno' AND p.primary_email IS NOT NULL;
```

## JOIN-Limited Email Query (Alternative)

```sql
-- For verified email records only (smaller, more reliable)
SELECT COUNT(DISTINCT e.person_id)
FROM people.pipelines pl
JOIN people.emails e ON e.person_id = pl.person_id
WHERE pl.pipeline = 'oliabo_fresno';
```

## Recommendation

Report both numbers in cycle reports:
- `email_verified_count` — primary_email count (1,668) for coverage percentage
- `email_attached_count` — JOIN count (64-82) for enrichment tracking