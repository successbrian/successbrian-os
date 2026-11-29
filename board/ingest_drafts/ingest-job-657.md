# Ingest draft — job 657 (2026-11-24T07:42:57)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=657 captures=[3035, 3036] usage={'prompt_tokens': 452, 'completion_tokens': 97, 'total_tokens': 549, 'model': 'penny'}
GAMMA: gamma verdict not landed within 600s (bus event 1894 dispatched; draft proceeds without it)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3035
FACTS:
- ECB aims to start accepting securities issued on platforms licensed under the EU’s distributed ledger pilot program in June 2027 (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2027-06-01 (start accepting securities)
- 2026-10-27 (checked via bridge_poller)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3036
FACTS:
- BTC price gains 12% from $55K (NONE if none)
DECISIONS:
- NONE (NONE if none)
PEOPLE:
- NONE (NONE if none)
DATES:
- 2026-10-27 (checked via bridge_poller) (NONE if none)
OPEN_ITEMS:
- NONE (NONE if none)
FLAGS:
- NONE (NONE if none)

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3035, #3036 — 2026-11-24T07:42:57

**Miniflux: ECB to let banks pledge more tokenized securities as collateral** (capture #3035)
- ECB aims to start accepting securities issued on platforms licensed under the EU’s distributed ledger pilot program in June 2027 (NONE if none)

**Miniflux: BTC price gains 12% from $55K: Three things to know in Bitcoin this week** (capture #3036)
- BTC price gains 12% from $55K (NONE if none)
- NONE (NONE if none)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3035): 2027-06-01 (start accepting securities) -> calendar / record
- [ ] DATE (from #3035): 2026-10-27 (checked via bridge_poller) -> calendar / record
- [ ] PEOPLE (from #3036): NONE (NONE if none) -> people record
- [ ] DATE (from #3036): 2026-10-27 (checked via bridge_poller) (NONE if none) -> calendar / record
- [ ] OPEN (from #3036): NONE (NONE if none) -> follow-up
