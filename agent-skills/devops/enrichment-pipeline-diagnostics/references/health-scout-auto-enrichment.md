# Health-Scout Auto-Enrichment Pipeline Observation

## Context

When health-scout prospects are inserted into `people.people` with `source='health-scout'` and `status='new'`, they are automatically picked up by the enrichment pipeline within hours.

## Observation

The `blood-sugar-scout` cron job (runs every 2 hours) monitors for new `health-scout` source records. When it finds records with `status='new'`, it automatically processes them:

1. `new` → `processing` — DeepSeek email validation + holehe checks begin
2. `processing` → `enriched` — Social profile lookup + enrichment complete

## Verification (August 25, 2026 session)

10 new health-scout prospects were inserted at 22:30+ with `status='new'`. By verification time (within 2-4 hours), 9 of 10 had been promoted:
- 6 in `processing` status
- 3 in `enriched` status
- 1 still `new` (not yet reached by the cron cycle)

## Key Takeaway

A record that was just inserted as `status='new'` may show as `processing` or `enriched` when verified later. Do not treat this as an error or data issue — the pipeline is working correctly. Verify prospects by checking:
- `source = 'health-scout'`
- Email linkage in `people.emails` (person_id FK exists, email matches)
- NOT by checking that `status` is still `'new'`
