# MSV Queue Manager: Redis Replacement Audit (2026-09-13)

## Purpose

This note records the intended and observed state of the n8n workflow designed to remove Redis as the MSV task-queue middleware.

## Observed workflow

Instance: n8n-fresno on K11-ALPHA (port 5678). — **CORRECTION (Sep 13 2026): The workflow does NOT exist on Node Zero (srv1485029, 100.118.196.66).** The audit confirmed the workflow record on Alpha SBOS n8n-fresno; Node Zero bare-metal SQLite n8n has 16 workflows but MSV Queue Manager is NOT among them. The ID `fdc6c4a9-874a-416b-a58c-74d443584d75` was from Alpha SBOS audit, not Node Zero.

Workflow (Alpha SBOS n8n-fresno):
- Name: MSV Queue Manager - Redis Replacement
- ID: `fdc6c4a9-874a-416b-a58c-74d443584d75`
- State: inactive/archived, trigger count 0
- Role: previously the primary MSV enrichment orchestration workflow

**Node Zero verification (Sep 13 2026):** Query of `/root/.n8n/database.sqlite` returned 16 workflows (Agent Comms ×4, CRM ×5, Crypto Intel, Penny ×3, Gemini, YouTube→CRM, Rural Freeze ×2, Test ×2). No MSV Queue Manager workflow exists. The goal ID 1623 in SBOS is a design task, not a reactivation task.

## Intended data flow

n8n is the coordinator, not the scraper:

1. Schedule trigger.
2. Query PostgreSQL for pending MSV tasks.
3. Claim a bounded batch directly from PostgreSQL.
4. Call the Python scraper or enrichment service.
5. Write verified results to the actual data tables.
6. Mark each task completed, failed, or not found.
7. Retry transient failures with bounded backoff.
8. Record production metrics and alerts.

The old Redis pattern used a producer, a Redis queue, polling workers, and bridge daemons. That added hidden failure points: stale queues, workers that appeared alive but produced zero output, and bridges that stopped without visible production.

## Design rules

- Use PostgreSQL as the durable work ledger; n8n owns scheduling, routing, retries, and visibility.
- Keep heavy scraping in a stateless Python service called through n8n HTTP Request nodes.
- Use `FOR UPDATE SKIP LOCKED` or an equivalent atomic claim operation for concurrency.
- Measure actual data writes and task completion, not process uptime or Redis queue depth alone.
- Use bounded batches, idempotent writes, and explicit terminal states.
- Never assume an archived workflow's exact implementation from its name. Inspect saved nodes/connections or recovered history first.

## Verification pattern

Before declaring success, verify all four layers:

1. n8n execution ran and claimed work.
2. The scraper service completed without repeated errors.
3. The expected PostgreSQL tables gained fresh rows.
4. Tasks moved from pending to a terminal state with correct outcomes.

A useful alert set is: no production writes in the expected window, high claimed-but-abandoned rate, repeated scraper errors, and queue age beyond the allowed threshold.

## User-facing explanation

When presenting this to Brian, explain one idea at a time: the old hidden queue, the simpler n8n coordinator, the actual decision needed, and one question. Do not dump several workflow options at once.
