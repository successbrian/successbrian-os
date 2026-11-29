# Ingest draft — job 885 (2026-11-27T02:44:12)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=885 captures=[3492, 3493, 3494] usage={'prompt_tokens': 528, 'completion_tokens': 242, 'total_tokens': 770, 'model': 'penny'}
GAMMA: gamma verdict not landed within 600s (bus event 2363 dispatched; draft proceeds without it)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3492
FACTS:
- The dialogue packet is the content core of the Saturday podcast.
- The dialogue packet is a DRAW asset feeding the owned-audience chain.
- The podcast is a scheduled recurring asset (2026-10-31 and 2026-11-07 both pending).
DECISIONS:
- The item remains live because the podcast is monetizable.
PEOPLE:
- NONE
DATES:
- 2026-10-31 — Podcast scheduled date
- 2026-11-07 — Podcast scheduled date
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3493
FACTS:
- still-live, changed — The 2026-10-31 Saturday podcast is a DRAW asset in the owned-audience chain (visits → contacts → revenue).
DECISIONS:
- The podcast remains scheduled for Saturday publication and the TTS step is the final content gate before it ships.
PEOPLE:
- NONE
DATES:
- 2026-10-31 — The date of the podcast
- 2026-11-12 19:56 CST — The date of Brian's ruling
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3494
FACTS:
- The item is a 12-hour Crew2 blast scheduled for Sat Sep 26 (7am-7pm CDT)
- The ecosystem's own captures show this item was re-surfaced as "FIRST NEXT" multiple times across November 2026
- The "changed" component: the blast is now overdue by 5 days
- The ecosystem's re-evaluation confirms the day-job window passed without the blast being driven
- The item remains live because the money it was meant to produce (Crew2 closes at ~$300/sale) was never harvested
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-15 — DO THIS ONE FIRST
- 2026-09-26 — Scheduled blast date
- 2026-11-12 19:56 CST — Brian's ruling date
OPEN_ITEMS:
- Drive Sat Sep 26 Crew2 12hr blast (7am-7pm CDT)
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3492, #3493, #3494 — 2026-11-27T02:44:12

**REAP DEEP (overdue): [Saturday podcast (2026-10-31)] Dialogue packet written (check tools/tts/pronunciation.md ** (capture #3492)
- The dialogue packet is the content core of the Saturday podcast.
- The dialogue packet is a DRAW asset feeding the owned-audience chain.
- The podcast is a scheduled recurring asset (2026-10-31 and 2026-11-07 both pending).
- The item remains live because the podcast is monetizable.

**REAP DEEP (overdue): [Saturday podcast (2026-10-31)] TTS audio generated (tools/tts/make_episode.py)** (capture #3493)
- still-live, changed — The 2026-10-31 Saturday podcast is a DRAW asset in the owned-audience chain (visits → contacts → revenue).
- The podcast remains scheduled for Saturday publication and the TTS step is the final content gate before it ships.

**REAP DEEP (overdue): FIRST NEXT 2026-11-15 — DO THIS ONE FIRST: Drive Sat Sep 26 Crew2 12hr blast (7am-7pm CDT)** (capture #3494)
- The item is a 12-hour Crew2 blast scheduled for Sat Sep 26 (7am-7pm CDT)
- The ecosystem's own captures show this item was re-surfaced as "FIRST NEXT" multiple times across November 2026
- The "changed" component: the blast is now overdue by 5 days
- The ecosystem's re-evaluation confirms the day-job window passed without the blast being driven
- The item remains live because the money it was meant to produce (Crew2 closes at ~$300/sale) was never harvested

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3492): 2026-10-31 — Podcast scheduled date -> calendar / record
- [ ] DATE (from #3492): 2026-11-07 — Podcast scheduled date -> calendar / record
- [ ] DATE (from #3493): 2026-10-31 — The date of the podcast -> calendar / record
- [ ] DATE (from #3493): 2026-11-12 19:56 CST — The date of Brian's ruling -> calendar / record
- [ ] DATE (from #3494): 2026-11-15 — DO THIS ONE FIRST -> calendar / record
- [ ] DATE (from #3494): 2026-09-26 — Scheduled blast date -> calendar / record
- [ ] DATE (from #3494): 2026-11-12 19:56 CST — Brian's ruling date -> calendar / record
- [ ] OPEN (from #3494): Drive Sat Sep 26 Crew2 12hr blast (7am-7pm CDT) -> follow-up
