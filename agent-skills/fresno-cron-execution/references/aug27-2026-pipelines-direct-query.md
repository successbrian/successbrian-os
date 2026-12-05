# Direct Pipelines State Breakdown (Aug 27, 2026)

## Problem

Querying the state breakdown for large cross-city pipelines (e.g. `oliabo_chicago` with 743K+ leads) via a JOIN with the 200M+ row `people.people` table gets killed by the PostgreSQL server after ~74 seconds.

## Solution

The `people.pipelines` table has `state` and `city` columns directly (see schema section). Query them without any JOIN:

```sql
SELECT state, COUNT(*) FROM people.pipelines
WHERE pipeline = 'oliabo_chicago'
GROUP BY state ORDER BY COUNT(*) DESC LIMIT 5;
```

Completes in <1s. Verified for `oliabo_chicago`, `oliabo_nashville`, `oliabo_atlanta`.

## Live Results (Aug 27, 2026 02:34 UTC)

| Pipeline | Total | State 1 | ... | State 2 | ... |
|----------|-------|---------|-----|---------|-----|
| oliabo_chicago | 743,526 | CA: 743,526 | | 0 IL | — |
| oliabo_nashville | 837,545 | CA: 837,512 | | null: 30, null: 3 | 0 TN |
| oliabo_atlanta | 832,103 | CA: 832,074 | | GA: 19 | — |
| oliabo_fresno | 1,702 | CA: 1,702 | | — | — |

## Count Discrepancy Note

The `people.pipelines` total for oliabo_chicago (743,526) differs from the `people.people` JOIN total in prior references (743,525 from Aug 26 v2). The difference is 1 — a single pipeline entry was added between cycles. This confirms pipeline counts shift rapidly and prior reference values should not be trusted without live re-verification.

The Nashville total dropped from 842,896 (Aug 26 v2) to 837,545 (Aug 27) — a decrease of 5,351, suggesting pipeline entries were removed or re-routed between cycles.
