# Sep 7, 2026 — Business Credit Prospector Run

## Session Outcome
- Ran `business_credit_prospector.py` → 30+ raw GitHub commit candidates
- Applied founder-grade filter (grade ≥ 2) → 8 candidates
- Dropped 2 brand-name entries (`Energy World`, `Taylor Ancapital`)
- Inserted 6 new prospects into `people_unified` (IDs 288761497–288761502)

## New Prospects Inserted
| ID | Name | Email | Source Term |
|----|------|-------|-------------|
| 288761497 | Chris Garin | chris.mgarin@gmail.com | corporate credit card |
| 288761498 | Christian Kohlberg | christian.kohlberg@gmail.com | duns number business |
| 288761499 | Marlen Melis | marlen.melis.06@gmail.com | funding round |
| 288761500 | Samuel Bharti | samuelbharti.io@gmail.com | just raised funding |
| 288761501 | Amarnath Bekal | amarnath.bekal@gmail.com | funding round |
| 288761502 | Kane Foster | kane.foster@ymail.com | credit builder service |

## Cache Harvest Result
- `credit_scout_followup_harvest.py 10 '/tmp/bizcredit_repos_fresh'` → 83 grade-≥2 candidates, **0 net-new inserts**
- All 83 candidates already in DB from prior cycles
- **Conclusion:** Fresh-repo cache is exhausted for new inserts; GitHub commit search is the only fresh source

## Bugs / Fixes Applied
1. **Idle PostgreSQL connections blocking inserts:** Killed 1 idle conn idle >5min via `pg_terminate_backend(17764)` before inserts would succeed.
2. **`business_credit_prospector.py` email contamination:** The script reuses a single `email` variable across loop iterations; JSON output shows the same email for all entries. Filtering must be done from the live script stdout, not the JSON file.
3. **`credit_scout_followup_harvest.py` source tag:** Inserts with `source='github-repo'`, not `'credit-scout'`. Post-insert verification must JOIN on `people.emails`, not filter by source.

## Method Effectiveness (This Session)
| Method | Prospects | Notes |
|--------|-----------|-------|
| GitHub commit search (`business_credit_prospector.py`) | 6 inserts | Only fresh source; cache harvest exhausted |
| Cache harvest (`credit_scout_followup_harvest.py`) | 0 inserts | 83 candidates, all already in DB |
| HN API / Show HN | 0 inserts | Saturated, not run this session |
