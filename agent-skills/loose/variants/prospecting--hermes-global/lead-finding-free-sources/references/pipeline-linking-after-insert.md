# Pipeline Linking After People Insertion

**Established:** July 7, 2026

## The Problem

Inserting into `people.people` does NOT add pipeline entries. The `people.pipelines` table tracks pipeline membership separately. Without the linking step, new leads are invisible to pipeline queries like:
```sql
SELECT COUNT(*) FROM people.pipelines WHERE pipeline = 'oliabo_atlanta';
```

The `people.pipelines` table has these columns (Jan 26, 2026):
- `person_id`, `pipeline`, `status`, `city`, `state`, `lead_score`
- `date_entered`, `date_exited`, `entry_method`, `exited_reason`
- `notes`, `country` (default 'US'), `email_id`, `phone_id`, `preferred_contact`

**There is NO `source` column on `pipelines`.** The source lives on `people.people` only.

## The Fix — Batch Pipeline Linking

After any batch insert into `people.people`, run this to link them to a pipeline:

```python
import psycopg2

def assign_to_pipeline(conn, pipeline_name, source_pattern, status='suspect'):
    """Batch-assign un-pipelined people by source pattern to a pipeline.
    
    Args:
        conn: psycopg2 connection to people_unified
        pipeline_name: e.g. 'oliabo_atlanta'
        source_pattern: e.g. 'npi_atlanta_%'
        status: default 'suspect'
    Returns:
        Number of rows inserted
    """
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO people.pipelines (person_id, pipeline, status, city, state, lead_score)
        SELECT p.id, %s, %s, p.city, p.state, p.lead_score
        FROM people.people p
        WHERE p.source LIKE %s
        AND NOT EXISTS (
            SELECT 1 FROM people.pipelines pl
            WHERE pl.person_id = p.id AND pl.pipeline = %s
        )
        ON CONFLICT DO NOTHING
    """, (pipeline_name, status, source_pattern, pipeline_name))
    conn.commit()
    return cur.rowcount
```

This uses a **NOT EXISTS subquery** (fast even on the 200M-row `people.people` table) and `ON CONFLICT DO NOTHING` to skip any already-linked rows. Runs in ~3 seconds for 13K records.

## Verification

After linking, verify both counts match:

```sql
-- People matching the source pattern
SELECT COUNT(*) FROM people.people WHERE source LIKE 'npi_atlanta_%';

-- Pipeline entries for those people
SELECT COUNT(*) FROM people.pipelines pl
JOIN people.people p ON p.id = pl.person_id
WHERE pl.pipeline = 'oliabo_atlanta' AND p.source LIKE 'npi_atlanta_%';
```

If they don't match, some people weren't linked — re-run the batch insertion.

## Scaling Notes

| Batch Size | Time | Notes |
|-----------|------|-------|
| 500 people | <1s | |
| 5K people | ~1s | |
| 13K people | ~3s | Confirmed Jul 7, 2026 on `people_unified` |

The `ON CONFLICT DO NOTHING` is safe even for a first run (no rows conflict) and prevents double-linking on re-runs.
