# Priority Allocation System - Session Notes (June 28, 2026)

## Implementation

**Script:** `/home/unified_people_pipeline/scripts/priority-allocator.py`

Feeds into existing `vera_enricher.py` daemon which pulls `vera_enrich` tasks from `people.tasks ORDER BY priority DESC`.

### Priority Levels

| Pool | High Priority % | Priority Value | Notes |
|------|-----------------|--------------|-------|
| MN leads | 66% | 65 | State='MN', must have first_name, last_name, email |
| DrJerryZoom | 34% | 50 | Any prospect with full name + email |
| Remaining | n/a | 40 | Matches existing vera_enrich default |

### Task Type

All inserted as `task_type='vera_enrich'` to integrate with existing worker at:
`/home/successbrian/.hermes/profiles/vera/scripts/vera_enricher.py`

### Trigger Threshold

Run when `pending tasks with priority >= 50` drops below ~20.

### SQL Pattern for Worker

```sql
-- Existing vera_enricher.py already uses this pattern
SELECT t.id, p.first_name, p.last_name, p.city, p.state, e.email
FROM people.tasks t
JOIN people.people p ON p.id = t.person_id
JOIN people.emails e ON e.person_id = p.id
WHERE t.task_type = 'vera_enrich' AND t.status = 'pending'
ORDER BY t.priority DESC, t.created_at ASC
LIMIT 50 FOR UPDATE SKIP LOCKED;
```

### Current Priority Distribution in people.tasks

| Priority | Task Type | Count |
|----------|-----------|-------|
| 65,60 | tt_enrich | 104 |
| 50 | holehe_enrich, tt_enrich | 88,283 |
| 40 | vera_enrich | 104,466 |
| 7 | msv_lookup, searxng_name_search | 1,387,008 |

Worker processes priority=65 first, then 50, then 40, then 7.