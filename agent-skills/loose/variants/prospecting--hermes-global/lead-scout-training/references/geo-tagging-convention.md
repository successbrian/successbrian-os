# Geography Tagging Convention

## Rule
Store geography as tags in the `tags TEXT[]` column with a `geo:` prefix. 
**No separate columns per city.** The GIN index on tags handles everything.

## Convention
```
'geo:edina_25mi'     → within ~25 miles of Edina, MN
'geo:chicago_25mi'   → within ~25 miles of Chicago, IL
'geo:nashville_25mi' → within ~25 miles of Nashville, TN
'geo:atlanta_25mi'   → within ~25 miles of Atlanta, GA
```

## Tagging a New City
```sql
UPDATE people.people
SET tags = array_append(tags, 'geo:chicago_25mi')
WHERE state = 'IL'
  AND city ILIKE ANY(ARRAY['chicago%','evanston%','oak park%'])
  AND NOT ('geo:chicago_25mi' = ANY(tags));
```

## Querying by Geography
```sql
-- Find people who need enrichment
SELECT * FROM people.people
WHERE 'geo:edina_25mi' = ANY(tags)
  AND msv_date IS NULL;

-- Find people ready to invite
SELECT p.*, e.email
FROM people.people p
JOIN people.emails e ON e.person_id = p.id
WHERE 'geo:edina_25mi' = ANY(tags)
  AND p.msv_result = 'found'
  AND p.lead_score >= 40;
```

## Rules
- Geography tags are **permanent** — they describe WHERE someone is, not what's been done to them.
- Never remove geography tags.
- Status fields (`msv_date`, `msv_result`) track processing progress.
- Adding a new city requires **zero schema changes** — just tag and query.
