# Ingest draft — job 446 (2026-11-21T14:56:55)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=446 captures=[2659] usage={'prompt_tokens': 731, 'completion_tokens': 279, 'total_tokens': 1010, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 1522)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2659
FACTS:
- epoch_capture_id=1755 (NONE if none)
- captures past epoch=767 (NONE if none)
- unprocessed (no capture_ingest row)=310 (NONE if none)
- split triaged=294 (NONE if none)
- raw=14 (NONE if none)
- discarded=2 (NONE if none)
DECISIONS:
- The check counts ANY capture past the epoch with no ingest row (NONE if none)
- 310 is dominated by 294 TRIAGED captures (NONE if none)
- The ingest producer/worker should not cover triaged captures (NONE if none)
- Ingest_freshness.py should exclude triaged/discarded captures and measure raw-only lag (NONE if none)
PEOPLE:
- Muse (NONE if none)
DATES:
- 2026-11-19 22:45 CST (NONE if none)
- 2026-11-19 22:42:58 (NONE if none)
OPEN_ITEMS:
- Should the ingest producer/worker also cover triaged captures, or should ingest_freshness.py exclude triaged/discarded captures and measure raw-only lag? (NONE if none)
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

(1) **Store assignment** — These are all engineering/ops decisions about the Intel Bridge ingestion pipeline, not personal data. They belong in **AnythingLLM workspace** (or a technical notes file), not people record, goal file, or calendar. No discard — they're substantive technical decisions.

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2659 — 2026-11-21T14:56:55

**Spencer cycle diagnosis: QA 682 ingest-freshness failure is a triaged-capture counting question, not a dead leg** (capture #2659)
- epoch_capture_id=1755 (NONE if none)
- captures past epoch=767 (NONE if none)
- unprocessed (no capture_ingest row)=310 (NONE if none)
- split triaged=294 (NONE if none)
- raw=14 (NONE if none)
- discarded=2 (NONE if none)
- The check counts ANY capture past the epoch with no ingest row (NONE if none)
- 310 is dominated by 294 TRIAGED captures (NONE if none)
- The ingest producer/worker should not cover triaged captures (NONE if none)
- Ingest_freshness.py should exclude triaged/discarded captures and measure raw-only lag (NONE if none)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #2659): Muse (NONE if none) -> people record
- [ ] DATE (from #2659): 2026-11-19 22:45 CST (NONE if none) -> calendar / record
- [ ] DATE (from #2659): 2026-11-19 22:42:58 (NONE if none) -> calendar / record
- [ ] OPEN (from #2659): Should the ingest producer/worker also cover triaged captures, or should ingest_freshness.py exclude triaged/discarded captures and measure raw-only lag? (NONE if none) -> follow-up
