# Session 2026-09-08: Blog Scout Handle/Descriptor Filter Gap

## Issue
During the Sep 8 2026 cron run, 12 prospects were inserted but several had handle/descriptor names that slipped through the quality filter:

| ID | Inserted Name | Issue |
|----|---------------|-------|
| 288816246 | Angelo Entrepreneur | "Entrepreneur" is a descriptor, not a surname |
| 288816245 | Superqa Conner | "Superqa" appears to be a handle |
| 288816244 | Crow Agent | "Agent" is a descriptor (agent aliases) |
| 288816240 | Meetling Paperclip | "Paperclip" appears to be a handle |
| 288816238 | Yaseen Mind11 | "Mind11" has numeric suffix |

## Root Cause
The `COMPANY_NAME_INDICATORS` list in `scripts/blog_scout_intent_run.py` was missing:
- `entrepreneur` — role/descriptor term
- `agent` — already documented in "Agent Alias & Fake Name Patterns (Sep 6, 2026)" but not in the actual list
- Handle-like terms: `paperclip`, `superqa`, `mind`, `crow`, `meetling`

## Fix Applied
Patched `scripts/blog_scout_intent_run.py` to expand `COMPANY_NAME_INDICATORS`:

```python
COMPANY_NAME_INDICATORS = ['publisher', 'admin', 'editor', 'team', 'company', 'corp', 'llc',
                           'inc', 'solutions', 'agency', 'media', 'group', 'studio', 'github', 'actions',
                           'entrepreneur', 'agent', 'paperclip', 'superqa', 'mind', 'crow', 'meetling']
```

Also updated comment: "reject as first_name or any name part" (the validation already iterates all name parts).

## Cleanup Needed
The 5 bad entries above should be removed using the FK constraint cleanup pattern:
```sql
DELETE FROM people.tasks WHERE person_id IN (SELECT id FROM people.people WHERE first_name='Angelo' AND last_name='Entrepreneur' AND source='blog-scout');
DELETE FROM people.emails WHERE person_id IN (SELECT id FROM people.people WHERE first_name='Angelo' AND last_name='Entrepreneur' AND source='blog-scout');
DELETE FROM people.people WHERE first_name='Angelo' AND last_name='Entrepreneur' AND source='blog-scout';
-- Repeat for other 4 entries
```

## Prevention
Future runs will reject these patterns at ingestion. Consider adding a broader heuristic: reject last names ending in digits (except Jr/Sr/II/III/IV/V) — already partially implemented in `is_valid_candidate` but could be stricter.