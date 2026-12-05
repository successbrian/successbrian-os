# Cycle Sep 1 2026 — Cache-Driven Followup Harvest

Run: `python3 credit_scout_followup_harvest.py 10`
Time: cron session, Sep 1 2026

## Cache Pool
- 184 cached clones discovered across `/tmp/bizcredit_repos*` (banks #3, #29, #31–#49, #fresh)
- Zero re-clone cost; mined via `git log --all --format='%an <%ae>'` directly against cached `.git` dirs

## Yield
- Total unique valid emails: 35,125
- Founder-grade candidates (grade>=2): 6,382
- Inserted: 10 (all grade-3, surname-in-personal-domain)
- Skipped (exists/err): 299 via indexed `people.emails` dedup

## Inserted Leads
| ID | Grade | Name | Email |
|---|---|---|---|
| 285801081 | 3 | David Sawatzke | d-git@sawatzke.dev |
| 285801082 | 3 | Damian Gryski | damian@gryski.com |
| 285801083 | 3 | Dan Hulton | dan@danhulton.com |
| 285801084 | 3 | Dan Keeley | dan@dankeeley.co.uk |
| 285801085 | 3 | Dan Schnau | dan@danschnau.com |
| 285801086 | 3 | Dan Ott | dan@dtott.com |
| 285801087 | 3 | Dan Littlejohn | dan@littlejohnconsulting.com |
| 285801088 | 3 | Dan Roscigno | dan@roscigno.com |
| 285801089 | 3 | Dane Strandboge | dane@strandboge.com |
| 285801090 | 3 | Daniel Blanco | daniel@blancomartin.com.ar |

## Verification
- All 10 rows confirmed in `people.people` with `source='credit-scout'`, `tags=['business_credit']`, `status='new'`
- All 10 have linked `people.emails` rows
- Post-insert verification used `JOIN people.emails` (not `status='new'`, per Aug 25 lesson)

## Notes
- Top-10 tail is uniformly grade-3; grade-2 leads remain in the 6,372-candidate tail for future passes
- Cache-driven harvest remains the highest-yield, zero-cost cycle while `/tmp/bizcredit_repos*` persists
- No HN intent search attempted this cycle (confirmed saturated Aug 27)
