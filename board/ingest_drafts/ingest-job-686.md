# Ingest draft — job 686 (2026-11-24T14:47:43)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=686 captures=[3124, 3125, 3126, 3127, 3128, 3129, 3130, 3131] usage={'prompt_tokens': 439, 'completion_tokens': 172, 'total_tokens': 611, 'model': 'penny'}
GAMMA: gamma verdict not landed within 600s (bus event 1951 dispatched; draft proceeds without it)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3124
FACTS:
- The staff guidance allows Bitcoin, Ether and payment stablecoins to count towards operating reserves.
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-10-27 — checked via bridge_poller
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3125
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-23 — filed
OPEN_ITEMS:
- surface these in the review passes
FLAGS:
- NONE

## CAPTURE 3126
FACTS:
- company is the unit of everything (NONE if none)
- Dashboard (pages/Dashboard.tsx) leads with live agents + current task, not charts (NONE if none)
- budget hard-stops as an everywhere-visible safety system — 80% soft warning then pause, incident surfaced on Dashboard/Costs/agent/project/sidebar/Decisions, resolved as a board approval (raise-and-resume / keep-paused) (NONE if none)
- a dedicated 'what needs (NONE if none)
DECISIONS:
- raise-and-resume / keep-paused (NONE if none)
PEOPLE:
- NONE
DATES:
- 2026-10-25 (ruling date) (2026-11-23) (context date)
OPEN_ITEMS:
- what needs (NONE if none)
FLAGS:
- needs a deeper look (NONE if none)

## CAPTURE 3127
FACTS:
- NONE
DECISIONS:
- Needs Brian (review_decisions waiting) promoted to first; (theirs has no infra incidents) -> 2. Blockers (gamma via lyra_program_status; VPS UNKNOWN, no li
PEOPLE:
- NONE
DATES:
- 2026-11-23 (SBOS Dashboard — design mapping from Paperclip)
- 2026-10-25 (Brian's ruling)
OPEN_ITEMS:
- Blockers (gamma via lyra_program_status; VPS UNKNOWN, no li
FLAGS:
- near-duplicate / needs a deeper look (Clarification needed on the incomplete statement)

## CAPTURE 3128
FACTS:
- SBOS Dashboard v1 BUILT — generator live on alpha (2026-11-23)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-23 — SBOS Dashboard built
- 2026-10-25 — Brian's ruling filed
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3129
FACTS:
- 4,060 open GitHub issues (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- Muse — chat discovery dump to the Intel Bridge (NONE if none)
- Brian — ruling 2026-10-25 (NONE if none)
DATES:
- 2026-11-23 19:06 CST (NONE if none)
OPEN_ITEMS:
- stuck work (729 queued pm_steps, 561 >14d, oldest 2026-10-24) (NONE if none)
FLAGS:
- NONE

=== CAPTURE #3129: GitHub issue-catalog audit — their failure themes vs ours (2026-11-23) ===
CONTEXT: Filed by Muse (chat discovery dump to the Intel Bridge, Brian's ruling 2026-10-25) at 2026-11-23 19:06 CST. Brian's method applied: mined Paperclip's 4,060 open GitHub issues into failure themes (context 40%, heartbeat 35%, install 28%, token 27%, duplicate 24%, retry 22%; most-commented = silent stalls/deadlocks), AutoGen + MetaGPT as comparators (token/loop/memory/install are field-wide; heartbeat/context mass is Paperclip-amplified; MetaGPT has only 13 open issues). Audited SBOS live against all 13 themes. PRESENT: stuck work (729 queued pm_steps, 561 >14d, oldest 2026-10-24); completion by
RAW:

## CAPTURE 3130
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-23 — Goal harness BUILT + live-tested
- 2026-10-25 — Muse filed the chat discovery dump
OPEN_ITEMS:
- assist-reviews (FAIL at birth, draft in flight)
FLAGS:
- NONE

## CAPTURE 3131
FACTS:
- canonical Brian inbox is successbrian_os.pending_questions (status 'open')
DECISIONS:
- NONE
PEOPLE:
- Muse — filed by
- Brian — correction by
- lyra — asker
- qwen-worker — asker
- life-ops — asker
- altair — asker
- spencer — asker
- meghan — asker
DATES:
- 2026-11-23 — Muse filed
- 2026-11-23 19:06 CST — Brian's correction
- 2026-11-23 19:13 CST — Muse filed (context)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3124, #3125, #3126, #3127, #3128, #3129, #3130, #3131 — 2026-11-24T14:47:43

**Miniflux: CFTC staff say exchanges can count Bitcoin toward operating reserves** (capture #3124)
- The staff guidance allows Bitcoin, Ether and payment stablecoins to count towards operating reserves.

**PROGRAM REGISTRY — exceptions 2026-11-23** (capture #3125)

**Paperclip dashboard study — what earns the praise, what it cannot show (2026-11-23)** (capture #3126)
- company is the unit of everything (NONE if none)
- Dashboard (pages/Dashboard.tsx) leads with live agents + current task, not charts (NONE if none)
- budget hard-stops as an everywhere-visible safety system — 80% soft warning then pause, incident surfaced on Dashboard/Costs/agent/project/sidebar/Decisions, resolved as a board approval (raise-and-resume / keep-paused) (NONE if none)
- a dedicated 'what needs (NONE if none)
- raise-and-resume / keep-paused (NONE if none)

**SBOS Dashboard — design mapping from Paperclip (2026-11-23)** (capture #3127)
- Needs Brian (review_decisions waiting) promoted to first; (theirs has no infra incidents) -> 2. Blockers (gamma via lyra_program_status; VPS UNKNOWN, no li

**SBOS Dashboard v1 BUILT — generator live on alpha (2026-11-23)** (capture #3128)
- SBOS Dashboard v1 BUILT — generator live on alpha (2026-11-23)

**GitHub issue-catalog audit — their failure themes vs ours (2026-11-23)** (capture #3129)
- 4,060 open GitHub issues (NONE if none)

**Goal harness BUILT + live-tested (2026-11-23): tiered Einstein cadence, movement-first looks, event triggers, consolidation, claim loop — plus WORTH, Paperclip, Magentic/MetaGPT, decomposition assist, effectiveness follow-up** (capture #3130)

**One Brian inbox — dashboard unified onto pending_questions (2026-11-23)** (capture #3131)
- canonical Brian inbox is successbrian_os.pending_questions (status 'open')

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3124): 2026-10-27 — checked via bridge_poller -> calendar / record
- [ ] DATE (from #3125): 2026-11-23 — filed -> calendar / record
- [ ] OPEN (from #3125): surface these in the review passes -> follow-up
- [ ] DATE (from #3126): 2026-10-25 (ruling date) (2026-11-23) (context date) -> calendar / record
- [ ] OPEN (from #3126): what needs (NONE if none) -> follow-up
- [ ] DATE (from #3127): 2026-11-23 (SBOS Dashboard — design mapping from Paperclip) -> calendar / record
- [ ] DATE (from #3127): 2026-10-25 (Brian's ruling) -> calendar / record
- [ ] OPEN (from #3127): Blockers (gamma via lyra_program_status; VPS UNKNOWN, no li -> follow-up
- [ ] DATE (from #3128): 2026-11-23 — SBOS Dashboard built -> calendar / record
- [ ] DATE (from #3128): 2026-10-25 — Brian's ruling filed -> calendar / record
- [ ] PEOPLE (from #3129): Muse — chat discovery dump to the Intel Bridge (NONE if none) -> people record
- [ ] PEOPLE (from #3129): Brian — ruling 2026-10-25 (NONE if none) -> people record
- [ ] DATE (from #3129): 2026-11-23 19:06 CST (NONE if none) -> calendar / record
- [ ] OPEN (from #3129): stuck work (729 queued pm_steps, 561 >14d, oldest 2026-10-24) (NONE if none) -> follow-up
- [ ] DATE (from #3130): 2026-11-23 — Goal harness BUILT + live-tested -> calendar / record
- [ ] DATE (from #3130): 2026-10-25 — Muse filed the chat discovery dump -> calendar / record
- [ ] OPEN (from #3130): assist-reviews (FAIL at birth, draft in flight) -> follow-up
- [ ] PEOPLE (from #3131): Muse — filed by -> people record
- [ ] PEOPLE (from #3131): Brian — correction by -> people record
- [ ] PEOPLE (from #3131): lyra — asker -> people record
- [ ] PEOPLE (from #3131): qwen-worker — asker -> people record
- [ ] PEOPLE (from #3131): life-ops — asker -> people record
- [ ] PEOPLE (from #3131): altair — asker -> people record
- [ ] PEOPLE (from #3131): spencer — asker -> people record
- [ ] PEOPLE (from #3131): meghan — asker -> people record
- [ ] DATE (from #3131): 2026-11-23 — Muse filed -> calendar / record
- [ ] DATE (from #3131): 2026-11-23 19:06 CST — Brian's correction -> calendar / record
- [ ] DATE (from #3131): 2026-11-23 19:13 CST — Muse filed (context) -> calendar / record
