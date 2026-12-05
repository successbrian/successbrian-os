# Sep 19 Cycle: Dedup Pitfall

## Name Parsing Inconsistency (Critical)

When checking if a crypto prospect already exists in `people.people`, searching by `first_name` + `last_name` produces false negatives because the same person's name is parsed differently across sources and cycles.

### Example: Alejo Thomas Ortega
| Source | first_name | last_name |
|--------|-----------|-----------|
| Original (prior cycle) | Alejo | Thomas Ortega |
| This cycle's parse | Alejo Thomas | Ortega |

Both valid parsings. A dedup query for `first_name='Alejo' AND last_name='Ortega'` finds NOTHING even though the person IS in the DB.

### Root Cause
The crypto-scout script splits names as `first=parts[0], last=parts[-1]` (everything except last word = first, last word = last). But prior cycles may have used different logic, storing first word as first_name and rest as last_name.

### Fix: ALWAYS Search by Email
Email is unique and parsing-invariant. When deduplicating:

```sql
-- CORRECT — works regardless of name parsing
SELECT id FROM people.people WHERE email = 'person@example.com';

-- WRONG — misses people with different name parsing
SELECT id FROM people.people WHERE first_name='Alejo' AND last_name='Ortega';
```

### Consequences This Cycle
- 5 people had email records in `people.emails` linked to person IDs but were missed by name-based checks
- Initial insert created 5 duplicate people records (IDs 290709163-290709167) with different name parsing
- Duplicate cleanup: FK-ordered delete (emails first, then people) via `DELETE FROM people.emails WHERE person_id IN (...)` then `DELETE FROM people.people WHERE id IN (...)`
- crypto-scout total back to 3,185 (no net change from duplicates)

### Verification Script Pattern
Check email exists first, then person. Never rely on name-only dedup.

### Related
- See `db-insertion-pitfalls.md` for psql RETURNING id multi-line capture bug
- See `github-crypto-leads.md` for proven repo banks and extraction methods
