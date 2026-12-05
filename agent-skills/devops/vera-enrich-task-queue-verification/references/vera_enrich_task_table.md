# Vera Enrich Task Table Reference (Session 2026-09-06)

## Correct Table
- `people_unified.people.tasks`

## Verification Query Result (2026-09-06 20:35 CDT)
```sql
SELECT COUNT(*) FROM people_unified.people.tasks WHERE task_type = 'vera_enrich' AND status = 'pending';
```
Returns: `0`

## Historical Notes
- Prior to Sep 6 2026, the enrichment-service-monitor skill incorrectly referenced `people.tasks`.
- The vera_enricher task query used `task_type IN ('vera_enrich', 'vera')` causing index misuse and timeouts.
- Fix: removed `'vera'` from the IN clause, allowing use of `idx_vera_enrich_claim_opt` partial index.
- After fix, monitor correctly leaves vera_enricher inactive when queue empty.

## Related Files
- enrichment-service-monitor skill (devops/enrichment-service-monitor)
- vera-enrich-task-queue-verification skill (this skill)