# Personal Connections Schema & Relative Storage

Table: `people.personal_connections` in `people_unified`.

## Schema

| Column | Type | Constraints |
|---|---|---|
| id | integer | PK, auto-increment |
| person_id | integer | FK → people.people(id), NOT NULL |
| connected_name | text | NOT NULL — the relative's full name as text |
| connected_person_id | integer | FK → people.people(id), NULLABLE |
| source | text | e.g. 'msv_dossier', 'msv_gamma', 'thatsthem_slow', 'msv_scraper' |
| notes | text | Optional |
| created_at | timestamp | Default now() |

## CRITICAL: No `relationship` column

The table does NOT have a `relationship` column (no 'relative', 'spouse', 'parent', etc.). The relationship type is encoded in the `source` column instead (e.g., `source='msv_gamma'` means "found as relative by the Gamma MSV scraper").

## FK Constraint

`connected_person_id` references `people.people(id)` but is NULLABLE. When the relative doesn't exist in the DB, set it to NULL. Setting it to `0` will FAIL the FK constraint silently (no error, row just doesn't insert with ON CONFLICT DO NOTHING).

## Storage Pattern

```sql
-- Relative NOT in the DB
INSERT INTO people.personal_connections (person_id, connected_name, connected_person_id, source)
VALUES (123, 'Jane Doe', NULL, 'thatsthem_slow');

-- Relative found in DB by name match
INSERT INTO people.personal_connections (person_id, connected_name, connected_person_id, source)
VALUES (123, 'John Smith', 456, 'msv_gamma');
```

## Sources in production (June 13, 2026)

| Source | Count | Origin |
|---|---|---|
| `msv_dossier` | 263,095 | Gamma MSV pipeline (legacy) |
| `msv_scraper` | 2,896 | Local Alpha MSV scrapers |
| `instagram_sipology_followers` | 45 | Instagram follower scrape |

## Bug History

**June 13 2026 — Wrong columns in That's Them slow scraper.**
Initial version used:
```python
INSERT INTO people.personal_connections (person_id, connected_person_id, relationship, source)
VALUES (%s, 0, 'relative', 'thatsthem_slow')
```
This was wrong in two ways: `connected_person_id=0` violates the FK, and `relationship` doesn't exist as a column. Fixed to use `connected_name` + `connected_person_id=NULL`. No data was lost because the scraper never successfully completed a request before the fix was deployed.
