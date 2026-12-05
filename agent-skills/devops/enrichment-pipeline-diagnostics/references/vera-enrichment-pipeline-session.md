# Vera Enrichment Pipeline — Session 2026-09-04 Findings

**Captured**: Friday, September 4, 2026 during production reactions triage.

## Key Discovery: Vera is the "Last Shot" in the Enrichment Funnel

The canonical enrichment funnel order (confirmed June 10, 2026):

```
MSV (primary) + thatsthem/similar → email found → holehe validates → social found → maigret → Vera
```

Vera runs **after** MSV, thatsthem, holehe, and maigret complete for a person. It is the catch-all for what those pipelines cannot find.

## People.tasks Vera Enrich Management

- **task_type = 'vera_enrich'** stores Vera enrichment jobs
- **Status distribution** (Sep 2026): completed (578430), cancelled (95722), not_found (13992), done (1), ~13993 not in terminal state
- **Task pull query** (vera_enricher.py):
  ```sql
  SELECT t.id AS task_id, t.person_id
  FROM people.tasks t
  WHERE t.task_type = 'vera_enrich'
    AND t.status = 'pending'
  ORDER BY t.priority DESC, t.created_at ASC
  LIMIT {batch_size}
  FOR UPDATE SKIP LOCKED
  ```
- **vera_queue_tasks.py** queues candidates: people with MSV + social enrichment done but not yet Vera
- **vera_mcal_staging** stores raw enrichment data (50 records as of Sep 2026)

## Vera Enricher Service Behavior

- **vera_enricher.service**: Type=simple, Restart=no, RestartSec=30
- Pulls pending tasks then exits gracefully after 5 cycles with "0 total enriched" when queue is empty
- Normal behavior: service designed to exit when its task queue is empty
- **Must NOT be restarted** if inactive with 0 pending tasks — this is expected completion, not failure
- Only restart if inactive AND has pending `vera_enrich` tasks (indicates actual crash with work remaining)

## Critical: Cross-DB Routing Awareness

- ** vera_enricher.py** runs from `/home/people_enricher/scrapers/vera/` (systemd vera_enricher.service)
- Stale copy at `~/.hermes/profiles/vera/scripts/vera_enricher.py` (Jun 23) is NOT deployed
- Always reference the systemd-deployed version, not profile dir copies
- Database: `people_unified` (NOT `ecosystem_central`)

## Production Reaction Integration

- **production_reactions.py** `--dry-run` now correctly shows "No active alerts" when metrics are verified
- **vera_enricher.vera_throughput** alert: add reaction map entry `{"fix": restart_vera_worker, "escalate_after_minutes": 30}` to react_to_alert reactions dict
- Only escalate after 30 min if not resolved — vera is a fast-cycling worker (not a batch cron)
- **Do NOT restart vera_enricher.service** if inactive with 0 pending tasks — this is normal completion

## Monitoring Guidance (from enrichment-pipeline-diagnostics)

When monitoring vera_enricher service state:

1. **Check if service is active** (via `systemctl is-active vera_enricher.service`)
   - If **active**: No action needed unless process health indicates issues
   - If **inactive**: Proceed to step 2

2. **Check for pending work**
   - `SELECT COUNT(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='pending'`
   - If **pending tasks > 0**: Service crashed while work remains → **restart needed**
   - If **pending tasks = 0**: Service completed work normally → **no restart** (expected behavior per design)

3. **Check process count**
   - If **zero processes AND pending tasks > 0**: Worker died mid-job → **restart needed**
   - If **zero processes AND pending tasks = 0**: Normal completion → **no restart**

This session confirmed: vera_enricher.service inactive with 0 pending tasks is normal completion, not a failure requiring restart.