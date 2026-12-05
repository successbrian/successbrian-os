# Enrichment Sampling Variance — Pipeline Signal Degradation

## Observation

On the `oliabo_chicago` pipeline at 401,670 records, enrichment rate varies significantly by sample size:

| Sample Size | Meaningful | % | 
|-------------|-----------|---|
| 50K (latest batch) | 1,569 | 3.1% |
| 100K (full pipeline) | 7,294 | 7.3% |

The 50K sample is **less than half** the rate of the 100K sample. This is not random variance — it's a systematic front-loading effect.

## Root Cause

NPI batch seeding adds **unenriched** records to the pipeline. The aggregate enrichment % is a weighted average of older enriched batches and newer unenriched batches:

```
enrichment% = (enriched_old + enriched_new) / (total_old + total_new)
```

When `total_new` grows (via batch seeding) but `enriched_new` stays near zero (recordings haven't been through Vera's enrichment pipeline yet), the aggregate % drops — even though absolute enriched count is stable or growing.

## Implications for All Pipelines

1. **Always report sample size.** A claim of "7.3% enrichment" is meaningless without knowing it's on 100K records (and may be 3.1% on the most recent 50K).
2. **Use a fixed-sample query** (e.g. `LIMIT 100000`) for longitudinal comparison, not `LIMIT 50000`. The smaller sample shifts toward unenriched territory as the pipeline outgrows it.
3. **Track absolute counts** alongside percentages. 7,294 meaningful on 401,670 total is the same absolute enrichment coverage as 7,294 on 300,000 — the % just looks worse because the denominator grew.
4. **Enrichment pipeline lag.** After a large NPI batch seeding (+23K, +7.5K, +7.2K), expect the enrichment % to drop for 1-2 cycles while Vera catches up. A declining % without a recent seeding event is a real enrichment bottleneck signal.
5. **Detection query for future cycles:**
   ```sql
   -- Check enrichment distribution by pipeline entry cohort
   SELECT DATE_TRUNC('hour', pe.created_at) AS cohort,
          COUNT(*) AS total,
          COUNT(*) FILTER (WHERE p.status IN ('enriched','verified','migrated','discovered')) AS enriched,
          ROUND(100.0 * COUNT(*) FILTER (WHERE p.status IN ('enriched','verified','migrated','discovered')) / COUNT(*), 1) AS pct
   FROM people.pipelines pe
   JOIN people.people p ON p.id = pe.person_id
   WHERE pe.pipeline = 'oliabo_chicago'
   GROUP BY cohort
   ORDER BY cohort DESC
   LIMIT 20;
   ```
