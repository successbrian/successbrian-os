# personal_connections Schema & Usage

## Table: `people.personal_connections`

Stores relationship edges (relatives, associates) discovered during enrichment.

| Column | Type | Constraints | Notes |
|--------|------|-------------|-------|
| id | integer | PK, auto | |
| person_id | integer | NOT NULL, FK→people.people.id | The person we enriched |
| connected_name | text | NOT NULL | The relative's name as text (e.g. "Jane Doe") |
| connected_person_id | integer | NULLABLE, FK→people.people.id | Their DB id if they exist in our database |
| source | text | | 'msv_dossier', 'thatsthem_slow', 'msv_scraper', 'instagram_sipology_followers' |
| notes | text | | Free text |
| created_at | timestamp | default now() | |

## Critical Rules

1. **`connected_name` is NOT NULL** — always set this to the relative's name
2. **`connected_person_id` is nullable** — set to NULL when the relative isn't a known lead in `people.people`. Never use `0` or any integer that doesn't correspond to an existing `people.people.id`
3. **No `relationship` column** — there is no relationship type field. Use `source` to indicate where the connection came from, and `notes` for relationship context

## Example INSERT (relative not in DB)
```sql
INSERT INTO people.personal_connections 
  (person_id, connected_name, connected_person_id, source)
VALUES 
  (1526789, 'Jane Doe', NULL, 'thatsthem_slow');
```

## Example INSERT (relative is in DB — lookup required)
```sql
-- First, find the relative's person_id
SELECT id FROM people.people 
WHERE first_name = 'Jane' AND last_name = 'Doe' 
  AND source = 'tracey_biller:hawaii'
LIMIT 1;

-- Then insert with FK
INSERT INTO people.personal_connections
  (person_id, connected_name, connected_person_id, source)
VALUES 
  (1526789, 'Jane Doe', 1536129, 'msv_dossier');
```

## Sources in Production (as of Jun 13, 2026)

| Source | Count | Origin |
|--------|-------|--------|
| `msv_dossier` | 263,095 | Gamma's MSV pipeline (lead_dossiers.relatives) |
| `msv_scraper` | 2,896 | Local MSV scrapers |
| `thatsthem_slow` | 0+ | That's Them slow scraper (new) |
| `instagram_sipology_followers` | 45 | IG follower scraping |

## Common Bug: `connected_person_id = 0`

Using `connected_person_id = 0` instead of `connected_name` + `connected_person_id = NULL`:
- Fails FK constraint (no row with id=0 in people.people)
- `ON CONFLICT DO NOTHING` silently drops the insert
- No relatives get stored

**Always use `connected_name` with `connected_person_id = NULL`** when the relative isn't in the DB.
