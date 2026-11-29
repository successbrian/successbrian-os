# Ingest draft — job 476 (2026-11-21T22:56:33)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=476 captures=[2722] usage={'prompt_tokens': 590, 'completion_tokens': 271, 'total_tokens': 861, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 1544)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2722
FACTS:
- 16x E5-2650 v2 (parts_inventory #33, 0 total for the lot)
- 4x E5-2650 v2 installed in X79-Node-1/-2
- 8x Xeon E5-2670 v2 (parts_inventory #7, 5 ea, note '4 per X79 system') is UNVERIFIED and may be a duplicate/erroneous record
DECISIONS:
- Do not count parts_inventory #7 as available inventory until resolved
PEOPLE:
- Brian — what is now known
DATES:
- 2026-11-20 — flagged in its notes
- 2026-07-19 — agent-seeded phantoms
OPEN_ITEMS:
- Uninstalled half of the 16-lot (8x E5-2650 v2)
- Installed-board count beyond the 2 running nodes is not confirmed
FLAGS:
- parts_inventory #7 claims 8x E5-2670 v2 that Brian says do not exist as separate stock (2026-11-20) - RECORD CONFIRMED

## Gamma deep pass (REAP verdict, verbatim)

Based on the flag and decision provided:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2722 — 2026-11-21T22:56:33

**RECORD CONFLICT - parts_inventory #7 claims 8x E5-2670 v2 that Brian says do not exist as separate stock (2026-11-20)** (capture #2722)
- 16x E5-2650 v2 (parts_inventory #33, 0 total for the lot)
- 4x E5-2650 v2 installed in X79-Node-1/-2
- 8x Xeon E5-2670 v2 (parts_inventory #7, 5 ea, note '4 per X79 system') is UNVERIFIED and may be a duplicate/erroneous record
- Do not count parts_inventory #7 as available inventory until resolved

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #2722): Brian — what is now known -> people record
- [ ] DATE (from #2722): 2026-11-20 — flagged in its notes -> calendar / record
- [ ] DATE (from #2722): 2026-07-19 — agent-seeded phantoms -> calendar / record
- [ ] OPEN (from #2722): Uninstalled half of the 16-lot (8x E5-2650 v2) -> follow-up
- [ ] OPEN (from #2722): Installed-board count beyond the 2 running nodes is not confirmed -> follow-up
