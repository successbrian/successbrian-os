# BC Scout Sep 19 Run — Session Detail

**Date:** Sep 19, ~01:22 CDT  
**Method:** Direct git clone (GitHub API at 0/60 rate limit)

## Results
- 14 new people + 15 emails inserted (IDs 290743331–290743366)
- 3 repos cloned: stripe-archive/jquery.payment (23 net-new), alirezarezvani/claude-skills (5 net-new), ever-co/ever-gauzy (5 net-new)
- 14/15 emails were completely fresh (0% DB overlap, checked against ALL sources)

## Channel Status
| Channel | Status |
|-----------|--------|
| Reddit | 403 — dead |
| Twitter/X | 401 — dead |
| HN Algolia REST API | 400 Bad Request — likely fully dead (was working Sep 17) |
| HN→GitHub matching | 0% (confirmed Sep 18-19) |
| GitHub API | 0/60 rate-limited |
| GitHub direct clone | **WORKING** — primary method |

## Key Pitfall: Duplicate Person Insert
During batch insert, Alex MacCaw got two person rows (IDs 290743331/290743340) because both emails were not yet in `people.emails` when the DO-block checked. Fixed via merge: UPDATE people.emails SET person_id=<keep> WHERE person_id=<dup>; DELETE person.

**Fix pattern for future runs:** Pre-dedup by person within the batch — use highest-scoring email per person as primary, insert person once, then add secondary emails via UPDATE/extra insert AFTER the batch.

## Name Mangling Note
Python `.title()` corrupts mixed-case names: `MacCaw` → `Maccaw`. Use curated title-map for known mixed-case tokens.