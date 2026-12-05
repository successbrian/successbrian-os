# msq_queue Non-Existence — Confirmed Oct 30 2026

## Finding

The `msq_queue` table does NOT exist in ANY database:
- ecosystem_central: NOT FOUND
- people_unified: NOT FOUND
- altair: NOT FOUND
- anythingllm: NOT FOUND

Verified via `information_schema.tables` on all four databases.

## Impact

The file `/home/people_enricher/msv_task_queue.py` references `msq_queue` — this is a **known pipeline gap**. The script's Feeder/Collector architecture (pulls scored people, inserts as people.tasks, reads completed tasks back) requires a queue table that does not exist.

## Workaround

Use `people_preferred_queue` in ecosystem_central (exists, UUID PK, but not designed for people enrichment — it's for auto-purchase rules) or create a new `msq_queue` table with appropriate columns.

## Related

The enrichment pipeline is structurally incomplete — no msv_queue, no people_emails, no msv_results, no Holehe/Thatsthem tables in ecosystem_central. Phone/address enrichment has never been possible on people_people legacy tables.
