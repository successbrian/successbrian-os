# Cross-Pipeline Fleet Comparison — Atlanta Scout

## Purpose

The Atlanta cycle script queries only the `oliabo_atlanta` pipeline. However, a fleet-wide comparison query provides useful context for orchestrators: relative pipeline sizes, growth rates, and anomalies (e.g. test pipelines, unexpected size gaps).

## Query

```sql
SELECT pipeline, COUNT(*)
FROM people.pipelines
WHERE pipeline LIKE 'oliabo_%'
GROUP BY pipeline
ORDER BY pipeline;
```

Fast — no JOINs, single table, indexed on `pipeline`. Always works regardless of row count.

## Fleet Composition (as of 2026-07-11 11:08 UTC)

| Pipeline | Records | Notes |
|----------|---------|-------|
| `oliabo_atlanta` | **407,920** | Atlanta — all suspect, plateau phase |
| `oliabo_atlanta_test` | 2 | Test/scratch records |
| `oliabo_chicago` | **343,077** | Chicago |
| `oliabo_chicago_test` | 10 | Test/scratch records |
| `oliabo_edina` | **1,328** | Edina — small pipeline, earlier stage |
| `oliabo_nashville` | **387,879** | Nashville |
| `oliabo_zoom` | **1,176,179** | Zoom/drjerry — largest by far |

**Total fleet-wide:** ~2.3M records across all Oliabo pipelines.

## Interpretation Signals

| Signal | What It Means |
|--------|---------------|
| Atlanta ≈ Nashville ≈ Chicago (300K-400K) | Mature scout pipelines at comparable scale |
| Zoom (1.18M) is 3x larger | Different source mix or longer-running pipeline |
| Edina (1.3K) is smallest | Earlier stage or different strategy |
| Test pipelines exist | Indicates active development/experimentation |
| Growth deltas between cycles | Concurrent inserts from sibling agents |

## When to Run

- **Every cycle** as a fleet-awareness step (optional but valuable for orchestrator reports)
- **When investigating pipeline anomalies** — if a pipeline is growing suspiciously fast or flat
- **When rebalancing discovery effort** — compare to see which markets are under-served relative to population

## Limitations

- Counts are live (real-time) and may differ slightly from state-file snapshots due to concurrent inserts
- Test pipeline counts are negligible but should be reported for transparency
- Zoom pipeline composition may overlap with other pipeline lead sources
