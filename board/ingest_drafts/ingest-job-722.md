# Ingest draft — job 722 (2026-11-24T22:05:14)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=722 captures=[3214, 3215] usage={'prompt_tokens': 432, 'completion_tokens': 76, 'total_tokens': 508, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3214
FACTS:
- Bitcoin sell-off driven by weak demand, forced liquidations: 21Shares (NONE)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-10-27 via bridge_poller (checked)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3215
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- Coinkite — Coldcard maker
DATES:
- 2026-10-27 — checked via bridge_poller
OPEN_ITEMS:
- Coldcard has yet to decide on compensation for affected customers
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3214, #3215 — 2026-11-24T22:05:14

**Miniflux: Bitcoin sell-off driven by weak demand, forced liquidations: 21Shares** (capture #3214)
- Bitcoin sell-off driven by weak demand, forced liquidations: 21Shares (NONE)

**Miniflux: Coldcard reveals how Bitcoin wallet flaw went undetected for over 5 years** (capture #3215)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3214): 2026-10-27 via bridge_poller (checked) -> calendar / record
- [ ] PEOPLE (from #3215): Coinkite — Coldcard maker -> people record
- [ ] DATE (from #3215): 2026-10-27 — checked via bridge_poller -> calendar / record
- [ ] OPEN (from #3215): Coldcard has yet to decide on compensation for affected customers -> follow-up
