# Cross-City Pipeline Contamination — Scale Finding (Aug 26, 2026)

## Summary

As of Aug 26, 2026, all cross-city scout pipelines in `people_unified.people.pipelines`
contain **hundreds of thousands of California leads each** — far larger than previously
documented (Jul–Aug 2026 references showed counts of 0–3,458). This finding emerged
when the `oliabo-chicago` pipeline returned 743,525 leads (100% CA, 0 IL) — a dramatic
increase from the 0 count reported just days earlier in the Aug 26 v1 reference.

## Pipeline Counts (Verified Aug 26, 2026)

| Pipeline | Total Leads | State Breakdown | Source |
|----------|------------|-----------------|--------|
| `oliabo_chicago` | **743,525** | 100% CA (0 IL) | people_unified.people.pipelines |
| `oliabo_nashville` | **842,896** | 841,888 CA, 7 MN, 3 empty, 1 TN | people_unified.people.pipelines |
| `oliabo_atlanta` | **832,103** | (CA majority, not state-broken down) | people_unified.people.pipelines |
| `oliabo_fresno` | 1,700 | 100% CA (curated subset) | people_unified.people.pipelines |
| `people.pipelines` total | 12,344,744 | All pipelines, all states | people_unified.people.pipelines |

## Key Insight

The pipeline name in `people.pipelines` does NOT indicate the scout's target state —
it indicates which **scout performed the discovery**. When `oliabo-atlanta` (or any
active scout) runs cross-city Fresno metro discovery, it inserts leads into its own
pipeline (`oliabo_atlanta`) with `city='Fresno'`, `state='CA'`. The pipeline name
stays as the discovering scout's pipeline, not the target city's.

This means:
- `oliabo_chicago` pipeline with 743,525 CA leads was populated by **another scout**
  (likely `oliabo-atlanta` or `oliabo-nashville` doing cross-city Fresno discovery),
  NOT by the Chicago scout (which is NOT REGISTERED on the hub — Scenario D).
- The 0 IL leads in the `oliabo_chicago` pipeline confirms cross-promo to Chicago is
  impossible: the scout is offline AND has 0 leads in its namesake state.

## Why v1 Reported 0

The Aug 26 v1 reference (`references/aug26-2026-fresno-cycle-execution.md`) reported
"Chicago pipeline: 0 leads in people_unified." Possible explanations:

1. **Stale query** — the v1 reference may have used a cached or different connection
2. **Timing** — the pipeline was populated between the v1 reference write and this cycle's
   execution (Aug 26, 2026, 22:34 UTC)
3. **Different query** — v1 may have queried a different table or database (ecosystem_central
   vs people_unified)

**Lesson**: Pipeline counts change rapidly. Always query the live database each cycle.

## Query Pattern

```sql
-- Check a specific pipeline's state distribution (fast — uses indexes)
SELECT p.state, COUNT(*)
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_chicago'
GROUP BY p.state
ORDER BY COUNT(*) DESC
LIMIT 5;

-- Check if a pipeline has ANY leads in a target state (fast)
SELECT COUNT(*)
FROM people.pipelines pl
JOIN people.people p ON pl.person_id = p.id
WHERE pl.pipeline = 'oliabo_chicago' AND UPPER(p.state) = 'IL';
```

**Performance note**: Simple `WHERE pipeline = 'X'` counts on the 12.3M-row
`people.pipelines` table complete in <1s. JOIN with `people.people` for state
GROUP BY also completes in <120s. The `NOT EXISTS` subquery pattern documented in
`fresno-cron-execution` times out on the 200M+ row `people.people` table — use
`LEFT JOIN ... IS NULL` instead.

## Strategic Implication

Cross-promo between city scouts is **never viable** when:
1. The target scout is NOT registered on the A2A hub (Scenario D), AND
2. The target pipeline has 0 leads in the target state (all CA-contaminated)

Both conditions are met for `oliabo-chicago` (offline + 0 IL leads). The massive
CA lead count (743,525) is a red herring — these are Fresno metro leads tagged
with the Chicago pipeline name by an active scout, not genuine Chicago leads.