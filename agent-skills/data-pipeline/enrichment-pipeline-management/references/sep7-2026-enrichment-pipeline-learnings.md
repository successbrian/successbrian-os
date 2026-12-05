# Session Learnings — Sep 7, 2026 Enrichment Pipeline

## NULL Occupation Ingestion Prevention

**Finding**: 115 people records from scout sources in the last 24h have NULL occupation, preventing targeted enrichment routing.

**Remedy**: Add `NOT NULL` constraint and `DEFAULT 'unknown'` at ingestion time for the `occupation` column in `people.people`. This prevents the issue from occurring rather than relying on post-hoc SQL cleanup routines.

**SQL example**:
```sql
ALTER TABLE people.people
ALTER COLUMN occupation SET DEFAULT 'unknown';

-- Add NOT NULL constraint for new inserts (existing rows may keep NULL if not migrated)
ALTER TABLE people.people
ALTER COLUMN occupation SET NOT NULL;
```

**Rationale**: Post-hoc cleanup (as documented in the `enrichment-pipeline-management` skill's Database Cleanup step) removes rows with NULL names, but preventing NULL at ingestion is more efficient and preserves data continuity.

## Vera Enrichment Backlog

**Finding**: 1,155 Oliabo leads missing emails — the Vera enrichment backlog is the single biggest revenue unblock.

**Remedy**: Prioritize enrichment pipeline health check and worker resumption for the Vera source. This represents a significant untapped revenue stream that requires dedicated throughput attention.

**Action**: Review `vera_enricher` task queue status, identify stuck claims, and resume the enrichment pipeline to recover these leads.

## DeepSeek Balance Hard Stop

**Finding**: DeepSeek balance went NEGATIVE (−$0.35 @ 22:40 UTC) — confirmed hard stop for ALL DeepSeek-funded enrichment, not just a forecast.

**Remedy**: Manual top-up at platform.deepseek.com/account required (CloudFront blocks automated checks). Service restarts cannot resolve this upstream authentication failure.

**Routine check**: Monitor DeepSeek balance before each enrichment run. When balance drops below the floor ($13), suspend DeepSeek-funded enrichment and switch to free fallback models.

**Reference**: The `two-layer-cron-bug-pattern` skill documents the broader dependency-health interaction: service health ≠ data production when upstream API dependencies are depleted.