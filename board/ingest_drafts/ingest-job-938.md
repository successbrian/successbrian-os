# Ingest draft — job 938 (2026-11-27T14:36:07)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=938 captures=[3564] usage={'prompt_tokens': 520, 'completion_tokens': 275, 'total_tokens': 795, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 2495)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3564
FACTS:
- Census: QA runner 12,466 runs/7d, 1,081 fail-runs
- Worst re-provers 595 (154 fail/7d, 30-min cadence, deploy gate expected dark)
- 597 (102/7d hourly)
- 3 (101/7d)
- Friction #74: checks 391/522 asserted daily rows vs a weekly producer
- pm_steps 1,254 queued vs 313 done/7d
- Sonic 4/4 slots busy in latest samples
DECISIONS:
- Applied lane-1: 595 interval 1800->21600s, 597 3600->21600s, 391+522 ->604800s weekly (friction #74 RESOLVED)
PEOPLE:
- NONE
DATES:
- 2026-11-27 (optimization pass)
- 2026-10-25 (Brian's ruling)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the sweep flags and decisions provided, here's the short verdict:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3564 — 2026-11-27T14:36:07

**Optimization pass 2026-11-27: waste census + QA cadence tightening** (capture #3564)
- Census: QA runner 12,466 runs/7d, 1,081 fail-runs
- Worst re-provers 595 (154 fail/7d, 30-min cadence, deploy gate expected dark)
- 597 (102/7d hourly)
- 3 (101/7d)
- Friction #74: checks 391/522 asserted daily rows vs a weekly producer
- pm_steps 1,254 queued vs 313 done/7d
- Sonic 4/4 slots busy in latest samples
- Applied lane-1: 595 interval 1800->21600s, 597 3600->21600s, 391+522 ->604800s weekly (friction #74 RESOLVED)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3564): 2026-11-27 (optimization pass) -> calendar / record
- [ ] DATE (from #3564): 2026-10-25 (Brian's ruling) -> calendar / record
