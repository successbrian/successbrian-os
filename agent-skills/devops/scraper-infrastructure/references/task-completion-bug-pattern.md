# Task Completion Mismatch Bug Pattern

## The Pattern
Scripts claim tasks with multiple `task_type` values but only complete one type, leaving the other stuck in `in_progress` forever.

## Production Examples (Jun 28, 2026)

### thatsthem_scraper.py
```python
# CLAIMS (line ~120)
WHERE task_type IN ('tt_enrich', 'enrich')

# PROCESSES: Both types correctly

# BUGGY COMPLETION (line ~45)
def mark_task_complete(conn, person_id):
    cur.execute("""
        UPDATE people.tasks 
        SET status='completed', completed_at=NOW()
        WHERE person_id=%s AND task_type='tt_enrich'  # BUG: Missing 'enrich'
    """, (person_id,))
```
**Result**: 9,600 `enrich` tasks stuck in `in_progress` for 13+ days.

### holehe_social_finder.py  
```python
# CLAIMS
WHERE task_type IN ('holehe_enrich', 'social_enrich')

# BUGGY COMPLETION
cur.execute("""
    UPDATE people.tasks 
    SET status='completed'
    WHERE person_id=%s AND task_type='holehe_enrich'  # BUG: Missing 'social_enrich'
""")
```
**Result**: 2,338 `social_enrich` tasks stuck in `in_progress`.

### send_zoom_invites.py - Wrong Column Reference
```python
# BUGGY QUERY
SELECT e.email
FROM people.emails e
WHERE e.holehe_status = 'valid'  # Column doesn't exist in people.emails!

# FIX: Join with email_social_tracker
LEFT JOIN people.email_social_tracker est ON est.email = e.email
WHERE COALESCE(est.holehe_status, 'pending') = 'done'
```
**Result**: Script found 0 prospects despite 74K emails and 500+ completed holehe validations.

## Detection Query
```sql
SELECT 
    task_type, status, COUNT(*) as cnt,
    MIN(created_at) as oldest
FROM people.tasks 
WHERE status IN ('processing', 'in_progress')
  AND created_at < NOW() - INTERVAL '1 day'
GROUP BY task_type, status
ORDER BY cnt DESC;
```

## Fix Template
```python
def mark_task_complete(conn, person_id, task_type=None):
    """Complete ALL claimed task types."""
    with conn.cursor() as cur:
        # Must match ALL types in the claim query
        if task_type:
            # Single type
            cur.execute("""
                UPDATE people.tasks 
                SET status='completed', completed_at=NOW()
                WHERE person_id=%s AND task_type=%s
            """, (person_id, task_type))
        else:
            # Multiple types - use IN clause
            cur.execute("""
                UPDATE people.tasks 
                SET status='completed', completed_at=NOW()
                WHERE person_id=%s AND task_type IN ('type_a', 'type_b')
            """, (person_id,))
```

## Prevention Checklist
1. When writing claim query, note all task types in the IN/OR clause
2. Ensure completion query handles ALL those types
3. Test: `grep -n "task_type.*IN\|task_type.*OR" script.py` then verify completion matches