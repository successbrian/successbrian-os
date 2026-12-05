# Task Completion Mismatch Bug - July 2026

## The Pattern
Scripts claim tasks with multiple `task_type` values but only complete one type, leaving the other stuck in `in_progress` forever.

## Examples Found in Production

### thatsthem_scraper.py (Jun 28, 2026)
- Claims: `task_type IN ('tt_enrich', 'enrich')`
- Processes: Both types correctly
- **Bug**: `mark_task_complete()` only updates `status='completed'` for `tt_enrich`
- **Result**: 9,600 `enrich` tasks stuck in `in_progress`

### holehe_social_finder.py (Jun 28, 2026)
- Claims: `task_type IN ('holehe_enrich', 'social_enrich')`
- Processes: Both types correctly  
- **Bug**: Completion query only handles `holehe_enrich`
- **Result**: 2,338 `social_enrich` tasks stuck

## Detection
```sql
SELECT 
    task_type, status, COUNT(*) as cnt
FROM people.tasks 
WHERE status = 'in_progress'
  AND created_at < NOW() - INTERVAL '1 day'
GROUP BY task_type, status
ORDER BY cnt DESC;
```

Any high count (>100) of stuck tasks of one type while another type flows is a red flag.

## Fix Checklist
1. Find the `fetch_tasks()` or `claim_records()` function
2. Note all `task_type` values in the WHERE clause
3. Find the completion function
4. Verify it handles ALL claimed types
5. Add missing types if needed

## Prevention Pattern
Always pair task claiming with completion handling:

```python
def fetch_tasks(conn):
    """Claim tasks of multiple types."""
    claimed_types = ['type_a', 'type_b', 'type_c']
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE people.tasks 
            SET status='in_progress' 
            WHERE task_type IN (%s) AND status='pending'
            RETURNING id, person_id, task_type
        """, (claimed_types,))
        return cur.fetchall()

def mark_complete(conn, person_id, task_type):
    """Complete ANY claimed task type."""
    # Must handle all types that fetch_tasks() can claim
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE people.tasks 
            SET status='completed', completed_at=NOW()
            WHERE person_id=%s AND task_type IN ('type_a', 'type_b', 'type_c')
        """, (person_id,))
```

## Related
See `pipeline-bug-patterns.md` in the `altair-oliabo-coordination` skill for the general pattern and SQL templates.