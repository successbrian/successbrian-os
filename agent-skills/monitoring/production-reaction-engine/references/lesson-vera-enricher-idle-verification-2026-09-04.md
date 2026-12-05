# Lesson on vera_enricher idle state from 2026-09-04

## Key Insight
Vera enrichment worker inactive by design when queue is empty — do not restart based solely on zero throughput.

## Context
Per enrichment service monitor lesson (2026-09-04): vera_enricher inactive by design — no restart when queue empty. Prevents unnecessary service churn.

## Relevance to Production Reaction Engine
When vera_enricher.vera_throughput alert triggers (0.0 vs 100.0 target):
- The reaction engine's fix function is `restart_vera_worker`
- However, restarting is only appropriate if the process is missing AND pending vera tasks > 0
- If the process is running but queue is empty (healthy-idle state), restarting is unnecessary and causes churn

## Verification Before Trusting Fix Function
Before allowing the reaction engine to execute `restart_vera_worker` for vera_throughput alerts:
1. Confirm process status: `ps aux | grep vera_enricher | grep -v grep`
2. Check pending vera tasks: `SELECT COUNT(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='pending';`
3. Check recent vera inserts: `SELECT COUNT(*) FROM people_vendor_enrichment WHERE created_at > NOW() - INTERVAL '15 minutes';`
4. Check enrichment pipeline: `SELECT status, COUNT(*) FROM raw_dump_enrichment_queue GROUP BY status;`

Only if process is missing AND pending vera tasks > 0 should the restart fix function be trusted to resolve the issue.

## Why This Matters
Restarting an idle vera_enricher worker:
- Consumes unnecessary system resources
- Increases restart counters artificially
- Does not improve throughput when queue is empty
- May mask underlying issues (e.g., upstream feeder failure) by creating false recovery signals

## Related Skills
See enrichment-service-monitor skill for detailed monitoring logic and verification steps.