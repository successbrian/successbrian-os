# Aug 31, 2026 — Nashville Search Cycle Findings

## NPI Status: FULLY SATURATED
- 0 net-new NPI providers for Fresno metro after cross-source dedup
- All core + edge taxonomies exhausted across 6 cities

## Orphan Reconciliation Yield
- **835 pipeline links** created in single cycle (batches of 500 + 335)
- No external HTTP required — pure DB join operation
- Fastest, most reliable post-saturation strategy

## Web Discovery Yield (Post-Saturation)
| Source | Extracted | Net-New After Dedup |
|--------|-----------|---------------------|
| wellness.com | 413 | 0 |
| Meetup.com | 159 | 0 |
| Direct business sites | 74 | 0 |
| **Total** | **646** | **0** |

## Garbage Filtering Lessons
- Meetup `__NEXT_DATA__` yielded non-person names: "Oceanside, USA", "Jorge G", "MARK IV", "Children's Clinic"
- wellness.com JSON-LD yielded "Children's Clinic" as Person type — must filter institution names
- ALL CAPS names are business entities, not people
- Skip lists must include: city names, state names, country names, credential abbreviations, common web noise words

## FK-Safe Deletion Pattern
```python
# Correct order for deleting leads with FK constraints:
# 1. Delete from phones first
DELETE FROM people.phones WHERE person_id = <id>;
# 2. Delete from pipelines
DELETE FROM people.pipelines WHERE person_id = <id>;
# 3. Delete from people
DELETE FROM people.people WHERE id = <id>;
```
Direct DELETE from people fails with: `update or delete on table "people" violates foreign key constraint "phones_person_id_fkey" on table "phones"`

## Pipeline Count
- Pre-cycle: 914,121
- Post-cycle: 914,958 (+835 from orphan reconciliation)
- Orphan recon entries: 29,210 total in pipeline
