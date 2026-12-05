# personal_connections Schema — Common Pitfall

The `people.personal_connections` table in `people_unified` stores relationship edges between people.

## Schema

| Column | Type | Required | Notes |
|--------|------|----------|-------|
| `person_id` | integer FK → people.people(id) | YES | The person we're enriching |
| `connected_name` | text | YES | The relative's name as text |
| `connected_person_id` | integer FK → people.people(id) | NO | NULL if relative not in our DB |
| `source` | text | NO | E.g., 'msv_dossier', 'msv_gamma', 'thatsthem_slow', 'spokeo' |
| `notes` | text | NO | Optional context |
| `created_at` | timestamp | Auto | NOW() default |

## Common Bugs Found Jun 13 2026

### Bug 1: Using `connected_person_id=0` instead of NULL
The FK constraint requires a valid `people.people(id)` or NULL. Zero (0) fails with FK violation or silently drops the row.

**WRONG:**
```sql
INSERT INTO personal_connections (person_id, connected_person_id, relationship, source)
VALUES (123, 0, 'relative', 'thatsthem_slow');  -- FK violation on connected_person_id=0
```

**RIGHT:**
```sql
INSERT INTO personal_connections (person_id, connected_name, connected_person_id, source)
VALUES (123, 'Jane Doe', NULL, 'thatsthem_slow');
```

### Bug 2: There is no `relationship` column
The table has `connected_name` (text) for the relative's name, not a `relationship` type column. The `source` column serves to categorize the origin of the relationship (e.g., which scraper found it).

### Bug 3: Omitting `connected_name`
This column is NOT NULL. Always provide the relative's full name.

### Best Practice

When a scraper finds a relative:
1. Look up the relative in `people.people` by name to set `connected_person_id`
2. If not found, set `connected_person_id = NULL`
3. Always set `connected_name` to the relative's name
4. Use `source` to identify which scraper found the relationship

```python
cur.execute("""
    SELECT id FROM people.people
    WHERE LOWER(TRIM(first_name || ' ' || last_name)) = LOWER(%s)
    LIMIT 1
""", [relative_name])
match = cur.fetchone()
connected_pid = match[0] if match else None

cur.execute("""
    INSERT INTO people.personal_connections
        (person_id, connected_name, connected_person_id, source)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT DO NOTHING
""", [person_id, relative_name, connected_pid, source])
```

## Related Tables

- `people.relationships` (legacy, in `ecosystem_central.lead_scraper.relationships`) — 479K UUID-based edges from old pipeline. Not synced to `people_unified.personal_connections`.
