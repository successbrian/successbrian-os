# Tier Taxonomy Fragmentation & Auto-Drop Rule Hole (audit 2026-08-26)

Verified against live `ecosystem_central` during the daily sweep. Two problems found;
both are unresolved as of this audit (flagged to Brian, not yet fixed).

## Problem 1 — `deal_tier` is fragmented (26 distinct values)

`marketplace_listings.deal_tier` carries FOUR+ incompatible grading vocabularies
written by successive grader generations. Nothing ever reconciled them. Full value
list by count (all statuses, 35,295 rows):

| value | count |
|---|---|
| DROPPED | 18688 |
| Excellent Deal | 9054 |
| Good Deal | 4916 |
| C | 669 |
| GOOD | 471 |
| FAIR | 252 |
| GREAT | 231 |
| A | 179 |
| Dropped | 163 |
| S | 158 |
| EXCLUDED | 133 |
| Steal | 90 |
| Insane | 86 |
| WATCH | 56 |
| (NULL) | 54 |
| B | 32 |
| Deal | 32 |
| Marginal | 8 |
| SNATCH | 8 |
| Non-Tech | 7 |
| REJECTED_OBSOLETE | 2 |
| REJECTED_OEM | 2 |
| Overpriced | 1 |
| D | 1 |
| Great Deal | 1 |
| STEAL | 1 |

Case collisions (same meaning, different spelling):
- `DROPPED` vs `Dropped`
- `GOOD` vs "Good Deal"
- `Steal` vs `STEAL`
- `GREAT` vs "Great Deal"

Active-tier spread is just as fragmented ("Good Deal" 864, C 418, WATCH 47, Deal 31,
A 16, S 9, B 8, SNATCH 7, "Excellent Deal" 5, EXCLUDED 5, DROPPED 4, Non-Tech 3,
Dropped 1, Overpriced 1, D 1).

Impact: front-end can't render a coherent tier badge; any `WHERE deal_tier = ...`
query silently misses case/spelling variants. Any deal-desk grading or reporting
work MUST `GROUP BY deal_tier` first and normalize, or explicitly account for the
variants. Fix = single canonical enum + backfill migration (letter grade S/A/B/C/D
is the cleanest target).

## Problem 2 — 10% auto-drop rule has a `Non-Tech` hole

The drop query excludes `deal_tier IN ('Non-Tech','non_tech')`, so overpriced
listings graded `Non-Tech` survive `status='active'` forever. Real examples (08-26):

| id | title | price | market | discount |
|---|---|---|---|---|
| 797379 | Xeon E5-2650 v4 | $654 | $48 | -999.99% |
| 797790 | Ryzen 5950X workstation | $1050 | $305 | -244.3% |
| 797789 | Ryzen 5950X workstation | $950 | $305 | -211.5% |

The daily sweep reported "below 10% (active): 3" but the true count was 6 — the
`Non-Tech` exclusion hid 3 of them.

Root cause of the negative discounts: the `pattern_match` grader prices a full
**workstation/PC bundle against a bare component comp** (5950X CPU ~$305) instead
of the whole system, so a $950 full build reads as 244% overpriced. Then `Non-Tech`
tier shields it from auto-drop. Net effect: misgraded AND protected from dropping.

## Operational facts (deal-desk DB access)

Two connection patterns coexist:
- `daily_sweep.py` and the sweep scripts: local socket `-h /var/run/postgresql -U successbrian`
  with `PGPASSWORD=GOMTIsgyJ95Nr2C@mqm2fGl9`, db `ecosystem_central`.
- `lib/db.py`: TCP `host=100.118.53.47` user `postgres` password `mavity-c0mpl3x-k3y-2026`.

`marketplace_listings` has NO `platform` column — the source field is `source`.
`discount_pct` CAN be negative (overpriced listings), so "below 10%" thresholds must
catch `discount_pct < 10` including negatives, not just `BETWEEN 0 AND 10`.
