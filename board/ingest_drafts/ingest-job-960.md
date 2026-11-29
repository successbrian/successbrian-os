# Ingest draft — job 960 (2026-11-27T18:12:57)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=960 captures=[3604, 3605, 3606, 3609] usage={'prompt_tokens': 585, 'completion_tokens': 214, 'total_tokens': 799, 'model': 'penny'}
GAMMA: gamma verdict not landed within 600s (bus event 2556 dispatched; draft proceeds without it)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3604
FACTS:
- failing_check_ids=3,63,64,133,142,146,191,192,195,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,278,280,283,284,285,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,401,419,421,422,423,424,430,439,454,458,475,480,497,502,571,573,595,596,597,614,616,617,618,634,675,677,684,685,738,745,752,799,800,802,815,817
DECISIONS:
- NONE
PEOPLE:
- Muse — filed the capture


## CAPTURE 3605
FACTS:
- AI-bubble collector evidence leg burned all 3 retries on a degenerate return (probe 187)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 15:47 CST — filed by Muse
- 2026-11-27 — review friction #80, lane 2
- 15:05 CST — bus event 2522, final attempt
- 16:05 — chain resets
OPEN_ITEMS:
- A fresh probe is the next angle
FLAGS:
- NONE

## CAPTURE 3606
FACTS:
- 124 failing QA checks classified A/B/C/D (NONE)
DECISIONS:
- Carry the split as a classification column on pm_project_checks (NONE)
PEOPLE:
- Muse (NONE)
DATES:
- 2026-11-27 (NONE)
OPEN_ITEMS:
- Recommendation to fold the split into decision 21 (NONE)
FLAGS:
- NONE

=== CAPTURE #3606: Checks-pass triage 2026-11-27: 124 failing QA checks classified A/B/C/D, 20 flipped to pass, C scopes and D blockers ===
CONTEXT: Filed by Muse (chat INTEL dump to the Intel Bridge — research result from a Brian-requested lookup, Brian's ruling 2026-10-25) at 2026-11-27 15:48 CST. 
RAW: CHECKS-PASS TRIAGE 2026-11-27 — all 124 failing QA checks classified and worked. Governing principle held throughout: a check passes by fixing what it watches; a check was corrected only where its own producer record proved the mis-specification, and each such correction is labeled below. Nothing was loosened, silenced, or marked done without a re-run.

HEADLINE SPLIT (the blended 124, decomposed): broken-state 35, unbuilt-gap 49, guards-reporting 40. The dashboard headline was NOT changed: QA 799's own definition contract-locks the headline key set (dashboard.py selftest asserts exactly decisions_waiting / pm_steps_queued / qa_failing). Recommendation: carry the split as a classification column on pm_project_checks, assigned at check registration, and fold it into decision 21 (dashboard-definition alignment), which already owns QA 799's definition.

RESULT: 20 checks flipped fail to pass on re-run through project_qa.py run-due: 37, 201, 274, 39

## CAPTURE 3609
FACTS:
- concept_planner.py selftest CONCEPT_PLANNER_OK (29/29) run live 2026-11-27
DECISIONS:
- PARTIAL (improvement_log row 28)
PEOPLE:
- Muse (chat discovery dump to the Intel Bridge)
- Brian (ruling 2026-10-25)
- Spencer (20-minute cycle verification sweep 2026-11-27 15:45 CST)
DATES:
- 2026-11-27 (live evidence check)
- 2026-11-20 (first check)
- 2026-11-13 (B14 landed)
OPEN_ITEMS:
- drive one real concept through intake-home-plan-file with Brian's go to prove live use, or record the planner dormant if no concept is ruled fileable
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3604, #3605, #3606, #3609 — 2026-11-27T18:12:57

**Spencer cycle: 105 QA checks failing** (capture #3604)
- failing_check_ids=3,63,64,133,142,146,191,192,195,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,278,280,283,284,285,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,401,419,421,422,423,424,430,439,454,458,475,480,497,502,571,573,595,596,597,614,616,617,618,634,675,677,684,685,738,745,752,799,800,802,815,817

**AI-bubble collector evidence leg burned all 3 retries on a degenerate return (probe 187)** (capture #3605)
- AI-bubble collector evidence leg burned all 3 retries on a degenerate return (probe 187)

**Checks-pass triage 2026-11-27: 124 failing QA checks classified A/B/C/D, 20 flipped to pass, C scopes and D blockers** (capture #3606)
- 124 failing QA checks classified A/B/C/D (NONE)
- Carry the split as a classification column on pm_project_checks (NONE)

**Verification PARTIAL: B14 concept-planner filing step has zero live use in 14 days (improvement_log row 28)** (capture #3609)
- concept_planner.py selftest CONCEPT_PLANNER_OK (29/29) run live 2026-11-27
- PARTIAL (improvement_log row 28)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #3604): Muse — filed the capture -> people record
- [ ] DATE (from #3605): 2026-11-27 15:47 CST — filed by Muse -> calendar / record
- [ ] DATE (from #3605): 2026-11-27 — review friction #80, lane 2 -> calendar / record
- [ ] DATE (from #3605): 15:05 CST — bus event 2522, final attempt -> calendar / record
- [ ] DATE (from #3605): 16:05 — chain resets -> calendar / record
- [ ] OPEN (from #3605): A fresh probe is the next angle -> follow-up
- [ ] PEOPLE (from #3606): Muse (NONE) -> people record
- [ ] DATE (from #3606): 2026-11-27 (NONE) -> calendar / record
- [ ] OPEN (from #3606): Recommendation to fold the split into decision 21 (NONE) -> follow-up
- [ ] PEOPLE (from #3609): Muse (chat discovery dump to the Intel Bridge) -> people record
- [ ] PEOPLE (from #3609): Brian (ruling 2026-10-25) -> people record
- [ ] PEOPLE (from #3609): Spencer (20-minute cycle verification sweep 2026-11-27 15:45 CST) -> people record
- [ ] DATE (from #3609): 2026-11-27 (live evidence check) -> calendar / record
- [ ] DATE (from #3609): 2026-11-20 (first check) -> calendar / record
- [ ] DATE (from #3609): 2026-11-13 (B14 landed) -> calendar / record
- [ ] OPEN (from #3609): drive one real concept through intake-home-plan-file with Brian's go to prove live use, or record the planner dormant if no concept is ruled fileable -> follow-up
