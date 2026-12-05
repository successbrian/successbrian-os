# people_unified.public.people_people Audit (Oct 25 2026)

## State Summary
- **47 rows total** (34 are duplicates of IDs 1-18: IDs 19-46 repeat same full_name + city + state)
- **Email**: 47/47 unique people have emails (53 total entries, 6 duplicate emails shared across people)
- **Occupation**: 47/47 have occupations
- **Phone**: 0/47 have phones
- **Address**: 0/47 have addresses (no address column on this table)
- **Social handles**: 0/47
- **Quality pass rate**: 0% (no phones/addresses/social handles)

## Duplicate Records (IDs 19-46)
| ID | Name | City | State | Dup of ID |
|----|------|------|-------|-----------|
| 19 | Beth Giles | Edina | MN | 13 |
| 20 | Mackenzie May | Bloomington | MN | 14 |
| 21 | Nicholas Hoffman | Plymouth | MN | 15 |
| 22 | Nargotra Neha9 | Plymouth | MN | 16 |
| 23 | Mason Mayer | Plymouth | MN | 17 |
| 24 | Andrew Karl | Plymouth | MN | 18 |
| ... | ... | ... | ... | ... |

## Duplicate Emails (6 shared across people)
- james.chen.options@gmail.com (IDs 8, 11)
- david.options.seattle@gmail.com (IDs 8, 11)
- robert.techcalls@gmail.com (IDs 2, 9)
- wellnessnomad1@gmail.com (IDs 5, 29)
- chris.coveredcalls@gmail.com (IDs 5, 29)
- mike.ward.wheel@gmail.com (IDs 10, 28)

## Schema
- PK: id (integer, serial)
- Columns: first_name, last_name, full_name, city, state, created_at
- Enrichment in separate tables: people_emails (person_id FK), people_occupations (person_id FK)
- NO address column, NO phone column, NO social_handles column
- Owner: memory_writer

## Conclusion
This table is stale legacy data (doTERRA Atlanta leads batch). NOT used for active enrichment. Active enrichment runs on `ecosystem_central.public.people` (211M+ rows) or `people_unified.people.people`. Recommend deduplication or deletion.