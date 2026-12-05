# Aug 7, 2026 Cycle Execution — Fresno Scout

## Cycle Summary
- **Timestamp**: 1786136885
- **Agent**: oliabo-fresno
- **Registration**: Re-registered (Scenario D guard)
- **Heartbeat**: `active` (clean, no spurious errors)
- **Messages found**: 0
- **Reports sent to**: altair (queued), meghan-alpha (queued)

## Fleet Changes
Cross-city scouts previously listed as NOT REGISTERED are now ACTIVE:
- `oliabo-nashville`: Active (host=alpha, role=scout)
- `oliabo-atlanta`: Active (host=alpha, role=scout)

Fleet total: 18 known, 16 active.

## Verified Schema Updates
- Events table: `people_unified.people.events` (NOT `people.oliabo_events`)
- Events columns: `event_name`, `event_date`, `city`, `state`, `pipeline`, `is_active`
- `is_active` is boolean/text flag — NOT `status`

## Pipeline Counts (Live)
| Metric | Count | Prior skill doc count |
|--------|-------|----------------------|
| Total | 147,230 | 137,504 |
| CA-only | 145,894 | 137,043 |
| Out-of-state | 1,302 | 461 |
| Email coverage | 77,086 | 84,462 |
| Wellness leads | 1,571 | 1,784 |
| MLM consultants | 1 | 8 |
| High-score (≥50) | 4,655 | 6,120 |

## Nashville Intelligence
- Nashville pipeline: 5,745 total, 5,745 CA-contaminated, 0 TN leads
- Nashville leads in ecosystem_central (TN + wellness/MLM keywords): 648
- No upcoming Nashville events in `people.events`
- Historical events only: Jul 9, 2026 (HoneyFire BBQ, BBQ Directory, Taco Directory), Jun 26, 2026 (Oliabo Brentwood TN)

## Cross-Promo Assessment
- Atlanta: Active on hub, but same-day competitor (Women's Wellness & Wealth Expo, Aug 15) blocks cross-promo
- Nashville: Active on hub, but pipeline is 100% CA-contaminated — no valid cross-promo
- Chicago: Not in active fleet list this cycle

## Pitfalls Encountered
1. `people.oliabo_events` does not exist — cross-database reference fails. Use `people_unified.people.events`.
2. `people.events` has no `status` column — use `is_active` instead.
3. Email coverage query returned 0 in initial script execution but 77,086 via direct terminal. Root cause: script execution artifact, not query issue. Verified with standalone debug script.
4. Skill docs (`fresno-scout-cycle`) list outdated cross-city scout status and pipeline counts. Recommend `hermes curator adopt fresno-scout-cycle` to enable patching.
