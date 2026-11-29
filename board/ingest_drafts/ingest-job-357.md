# Ingest draft — job 357 (2026-11-20T11:13:34)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=357 captures=[2471, 2472, 2473, 2474, 2475] usage={'prompt_tokens': 865, 'completion_tokens': 450, 'total_tokens': 1315, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 1381)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2471
FACTS:
- I didn't know when it was breaking... [I] just warned of trouble. (NONE)
DECISIONS:
- NONE
PEOPLE:
- Brian — what is now known
DATES:
- 2026-11-16 — when the correction was made
- 2026-10-25 — when the ruling was made
- 2026-10-23 — when the bubble thesis was on record
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 2472
FACTS:
- alpha holds two distinct GROQ_API_KEY values (NONE if none)
DECISIONS:
- create a fresh free key at console.groq.com and place it in ~/successbrian-os/.env as GROQ_API_KEY (NONE if none)
PEOPLE:
- Muse (NONE if none)
DATES:
- 2026-11-18 (filed) (NONE if none)
- 2026-11-18 (verified live) (NONE if none)
- 2026-10-25 (Brian's ruling) (NONE if none)
OPEN_ITEMS:
- create a fresh free key at console.groq.com and place it in ~/successbrian-os/.env as GROQ_API_KEY (NONE if none)
FLAGS:
- NONE (NONE if none)

## CAPTURE 2473
FACTS:
- Credentials live in .env — never hard-coded in source (put it in.env)
DECISIONS:
- put it in.env
PEOPLE:
- NONE
DATES:
- 2026-11-16 — Ruling date
- 2026-11-18 10:21 CST — Context filing date
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 2474
FACTS:
- SuccessBrian OS is pushed publicly to GitHub once a day on a standing schedule — main branch only, behind the pre-push credential scan, never force-pushed, and no fresh order is needed each day; a scan hit holds the push and is reported, never worked around.
DECISIONS:
- let's do a daily public push at an appropriate time daily
PEOPLE:
- Brian — who made the ruling
- Muse — who filed the context
DATES:
- 2026-11-16 — first push under the rule
- 2026-11-18 — second push run, held by scanner's self-match
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 2475
FACTS:
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,186,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,303,304,305,306,307,310,311,324,336,338,342,343,344,352,389,397,401,419,421,422,423,424,428,430,437,439,442,454,457,458,460,463,466,470,471,472,474,475,477,480,497,502,508,509,

## Gamma deep pass (REAP verdict, verbatim)

Based on the flags and decisions provided, here's my analysis:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2471, #2472, #2473, #2474, #2475 — 2026-11-20T11:13:34

**Brian's bubble clarification, verbatim (2026-11-16): 'I just warned of trouble' — follow-up to dig #2463** (capture #2471)
- I didn't know when it was breaking... [I] just warned of trouble. (NONE)

**Groq lane wired but DARK — both on-box GROQ_API_KEY values dead (verified 2026-11-18)** (capture #2472)
- alpha holds two distinct GROQ_API_KEY values (NONE if none)
- create a fresh free key at console.groq.com and place it in ~/successbrian-os/.env as GROQ_API_KEY (NONE if none)

**RULING (Brian, 2026-11-16): credentials live in .env — never hard-coded in source** (capture #2473)
- Credentials live in .env — never hard-coded in source (put it in.env)
- put it in.env

**RULING (Brian, 2026-11-16): daily public push of SuccessBrian OS to GitHub** (capture #2474)
- SuccessBrian OS is pushed publicly to GitHub once a day on a standing schedule — main branch only, behind the pre-push credential scan, never force-pushed, and no fresh order is needed each day; a scan hit holds the push and is reported, never worked around.
- let's do a daily public push at an appropriate time daily

**Spencer cycle: 131 QA checks failing** (capture #2475)
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,186,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,303,304,305,306,307,310,311,324,336,338,342,343,344,352,389,397,401,419,421,422,423,424,428,430,437,439,442,454,457,458,460,463,466,470,471,472,474,475,477,480,497,502,508,509,

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #2471): Brian — what is now known -> people record
- [ ] DATE (from #2471): 2026-11-16 — when the correction was made -> calendar / record
- [ ] DATE (from #2471): 2026-10-25 — when the ruling was made -> calendar / record
- [ ] DATE (from #2471): 2026-10-23 — when the bubble thesis was on record -> calendar / record
- [ ] PEOPLE (from #2472): Muse (NONE if none) -> people record
- [ ] DATE (from #2472): 2026-11-18 (filed) (NONE if none) -> calendar / record
- [ ] DATE (from #2472): 2026-11-18 (verified live) (NONE if none) -> calendar / record
- [ ] DATE (from #2472): 2026-10-25 (Brian's ruling) (NONE if none) -> calendar / record
- [ ] OPEN (from #2472): create a fresh free key at console.groq.com and place it in ~/successbrian-os/.env as GROQ_API_KEY (NONE if none) -> follow-up
- [ ] DATE (from #2473): 2026-11-16 — Ruling date -> calendar / record
- [ ] DATE (from #2473): 2026-11-18 10:21 CST — Context filing date -> calendar / record
- [ ] PEOPLE (from #2474): Brian — who made the ruling -> people record
- [ ] PEOPLE (from #2474): Muse — who filed the context -> people record
- [ ] DATE (from #2474): 2026-11-16 — first push under the rule -> calendar / record
- [ ] DATE (from #2474): 2026-11-18 — second push run, held by scanner's self-match -> calendar / record
