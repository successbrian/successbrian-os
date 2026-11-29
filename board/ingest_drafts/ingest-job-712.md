# Ingest draft — job 712 (2026-11-24T19:00:26)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=712 captures=[3164, 3165, 3166, 3167, 3168] usage={'prompt_tokens': 713, 'completion_tokens': 114, 'total_tokens': 827, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3164
FACTS:
- Buyers will pay VAT on top of the trade price in December (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-12-01 Moscow Exchange opens crypto trading (NONE if none)
OPEN_ITEMS:
- Russia’s tax code has no explicit exemption for foreign digital instruments (NONE if none)
FLAGS:
- NONE

## CAPTURE 3165
FACTS:
- Swiss central bank, UBS and SIX study ledger for tokenized settlement (NONE)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-10-27 (checked via bridge_poller)
- NONE (from context)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3166
FACTS:
- Borrowers would sell SKY to the protocol and use the proceeds to pay down their loans, freeing up funds for depositors in the stUSDS pool. (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE — what is now known
DATES:
- 2026-10-27 via bridge_poller
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3167
FACTS:
- Grayscale said Bitcoin’s bear market was its longest on record at 411 days and counting, though the 56% drop was the smallest percentage decline. (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-10-27 — checked via bridge_poller (NONE if none)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3168
FACTS:
- archive-first (224,678) (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- Brian — his standing role (NONE if none)
DATES:
- 2026-11-24 — judgement for order hour (NONE if none)
OPEN_ITEMS:
- fragment-pipeline pilot — pick one source family for the end-to-end build (design in AnythingLLM workspace fragment-pipeline) (NONE if none)
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3164, #3165, #3166, #3167, #3168 — 2026-11-24T19:00:26

**Miniflux: USDT buyers face 22% VAT when Moscow Exchange opens crypto trading** (capture #3164)
- Buyers will pay VAT on top of the trade price in December (NONE if none)

**Miniflux: Swiss central bank, UBS and SIX study ledger for tokenized settlement** (capture #3165)
- Swiss central bank, UBS and SIX study ledger for tokenized settlement (NONE)

**Miniflux: Sky lender proposes buyback of up to $50M to fund stUSDS withdrawals** (capture #3166)
- Borrowers would sell SKY to the protocol and use the proceeds to pay down their loans, freeing up funds for depositors in the stUSDS pool. (NONE if none)

**Miniflux: Grayscale calls Bitcoin ‘oversold’ at $62K but warns of AI risks** (capture #3167)
- Grayscale said Bitcoin’s bear market was its longest on record at 411 days and counting, though the 56% drop was the smallest percentage decline. (NONE if none)

**FIRST NEXT 2026-11-24 — DO THIS ONE FIRST: REAP DEEP (overdue): REAP DEEP (overdue, full): Email Intel capture + utilizatio** (capture #3168)
- archive-first (224,678) (NONE if none)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3164): 2026-12-01 Moscow Exchange opens crypto trading (NONE if none) -> calendar / record
- [ ] OPEN (from #3164): Russia’s tax code has no explicit exemption for foreign digital instruments (NONE if none) -> follow-up
- [ ] DATE (from #3165): 2026-10-27 (checked via bridge_poller) -> calendar / record
- [ ] DATE (from #3165): NONE (from context) -> calendar / record
- [ ] PEOPLE (from #3166): NONE — what is now known -> people record
- [ ] DATE (from #3166): 2026-10-27 via bridge_poller -> calendar / record
- [ ] DATE (from #3167): 2026-10-27 — checked via bridge_poller (NONE if none) -> calendar / record
- [ ] PEOPLE (from #3168): Brian — his standing role (NONE if none) -> people record
- [ ] DATE (from #3168): 2026-11-24 — judgement for order hour (NONE if none) -> calendar / record
- [ ] OPEN (from #3168): fragment-pipeline pilot — pick one source family for the end-to-end build (design in AnythingLLM workspace fragment-pipeline) (NONE if none) -> follow-up
