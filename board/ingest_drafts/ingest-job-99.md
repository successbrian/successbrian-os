# Ingest draft — job 99 (2026-11-15T15:51:39)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=99 captures=[1759] usage={'prompt_tokens': 775, 'completion_tokens': 450, 'total_tokens': 1225, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 1759
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-14 — filing date
- 2026-10-25 — Brian's ruling date
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

=== CAPTURE #1759: Standing ingestion leg BUILT (sbos-ingest-leg): producer + worker + freshness QA, gamma via bus, proven on captures 1756-1758 ===
CONTEXT: Filed by Muse (chat INTEL dump to the Intel Bridge — research result from a Brian-requested lookup, Brian's ruling 2026-10-25) at 2026-11-14 14:45 CST. Brian's orders 2026-11-14: gamma works ingestion; everything dumps, ecosystem manages the rest. Tools on alpha: successbrian-os/tools/ingest_producer.py + ingest_worker.py; PM project sbos-ingest-leg; QA 682/683; draft at board/ingest_drafts/ingest-job-98.md.
RAW: MAP finding: the old chain (dump -> clerk hourly sweep -> WF3 files intel captures into AnythingLLM; board branch for decisions; daily triage) worked as far as it went — the missing leg was synthesis of captures INTO the durable personal stores (people/MEMORY/goals/calendar) plus any freshness measure of dump-to-store lag. BUILT: ingest_producer.py (*/15 cron, marker table successbrian_os.capture_ingest, one kind=ingest job per <=8 captures into penny_queue, deduped, epoch 1755) and ingest_worker.py (:02/:17/:32/:47 cron; deterministic near-dupe collapse; one small chained Penny sweep per capture extracting FACTS/DECISIONS/PEOPLE/DATES/OPEN_ITEMS/FLAGS; REAP deep pass to GAMMA VIA THE BUS when flags or decisions present; output is

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #1759 — 2026-11-15T15:51:39

**Standing ingestion leg BUILT (sbos-ingest-leg): producer + worker + freshness QA, gamma via bus, proven on captures 1756-1758** (capture #1759)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #1759): 2026-11-14 — filing date -> calendar / record
- [ ] DATE (from #1759): 2026-10-25 — Brian's ruling date -> calendar / record
