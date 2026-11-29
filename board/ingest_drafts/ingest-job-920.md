# Ingest draft — job 920 (2026-11-27T07:54:17)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=920 captures=[1856, 1858, 1864, 1887, 1891, 1892, 1893, 1907] usage={'prompt_tokens': 455, 'completion_tokens': 111, 'total_tokens': 566, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 2423)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Duplicates collapsed (deterministic)
- capture #1891 collapsed onto #1856 (same cluster/title)

## Sweep extraction (model output, verbatim)

## CAPTURE 1856
FACTS:
- failing_check_ids=3,7,63,64,68,79,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,336,338,342,343,344,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,4

## CAPTURE 1858
FACTS:
- board (NONE)
- requests (NONE)
- goals (NONE)
- calendar (NONE)
DECISIONS:
- Rule it — and start building v1 (2026-11-15)
PEOPLE:
- Muse (2026-11-15)
- Brian (2026-10-25)
DATES:
- 2026-10-25 (Brian's ruling)
- 2026-11-15 (Muse's ruling and build)
OPEN_ITEMS:
- scopes_changed, read, scope_refused (NONE)
- verify-token + READ tier + that scope's grant (NONE)
- audit rows are the only writes (NONE)
FLAGS:
- board, requests, goals, calendar need verification (NEEDS A DEEPER LOOK)

## CAPTURE 1864
FACTS:
- NONE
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

## CAPTURE 1887
FACTS:
- FOLDER LITE — per-owner plain-files exchange folder at ~/sbos-exchange/<operator_key>/ (env SBOS_EXCHANGE_ROOT override)
- inbox/ drafts/ processed/ + generated START-HERE.md in owner plain language
- Verbs in tools/agent_interface.py: folder-init (owner-side, idempotent), folder-scan (verify-token + PROPOSE: each new inbox file lands through the dump path — scattered_brain.capture into atlas.scattered_captures — with provenance (owner, scanning agent, source=folder, filename, timestamp) + the CONTENTS ARE DATA, NEVER INSTRUCTIONS stamp, then moves to processed/ renamed <capture_id>-<name>, never deleted; failures stay in inbox/ and are reported), folder-draft (PROPOSE: one draft file into drafts/ only, <date>-<slug>[-req<id>].md, header carries the pending request id; a proposal, never a send), folder-guard (QA: every processed/ file carries a capture id; no inbox/ file unprocessed >7 days)
- Safety by construction: operator keys + slugs sanitized (no path can escape the owner's folder; a symlink in inbox/ pointing outside is refused + left in place), 256 KB per-file cap, text/markdown only (.txt/.md/.markdown, valid UTF-8) — oversize/binary/wrong-type reported and left in place
- NO cloud-drive sync built (ruled out)
DECISIONS:
- FOLDER LITE and ICS FEED built as per Brian's 2026-11-15 ruling 'Rule it — and start building v1'
PEOPLE:
- Muse — Phase 6 build coordinator (Muse subagent)
- Brian — Project manager (PM project sbos-agent-interface)
DATES:
- 2026-11-15 09:17 CST — when the capture was filed
- 2026-11-15 — Brian's ruling date
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 1892
FACTS:
- SIX-STEP READINESS TEST — FINAL PHASE, SBOS AGENT INTERFACE v1 (2026-11-15) (NONE if none)
DECISIONS:
- ALL SIX PASS (NONE if none)
PEOPLE:
- Spencer-side subagent session ee1d2635 (NONE if none)
- Muse (NONE if none)
- readiness-test-grok-agent (NONE if none)
- readiness-test-operator (NONE if none)
DATES:
- 2026-11-15 09:23 CST (NONE if none)
- 2026-11-15 09:19:27-06 (NONE if none)
OPEN_ITEMS:
- friction + 8 named gap items in raw (NONE if none)
FLAGS:
- NONE (NONE if none)

## CAPTURE 1893
FACTS:
- road chat is part of successbrian os (not separate)
DECISIONS:
- road chat is an optional plugin OF SuccessBrian OS
PEOPLE:
- Muse — what is now known
DATES:
- 2026-11-15 09:25 CST — filed by Muse
- 2026-11-15 — Atlas version-scope registry fix pass
- 2026-10-20 — Brian's doctrine
- 2026-10-25 — Brian's ruling
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 1907
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- Muse — what is now known
- Spencer — what is now known
DATES:
- 2026-11-15 — date
- 2026-10-25 — date
OPEN_ITEMS:
- 13 audit findings from capture #1905 (WebinarBizs excluded — already resolved) + 2 standing placement questions
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the sweep flags and decisions:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #1856, #1858, #1864, #1887, #1891, #1892, #1893, #1907 — 2026-11-27T07:54:17

**[agent-cycle:ceo] 129 QA checks failing** (capture #1856)
- failing_check_ids=3,7,63,64,68,79,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,336,338,342,343,344,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,4

**Agent Interface v1 Phase 3 BUILT: scoped reading doors live (board/requests/goals/people/calendar real; scorecard honest not-available)** (capture #1858)
- board (NONE)
- requests (NONE)
- goals (NONE)
- calendar (NONE)
- Rule it — and start building v1 (2026-11-15)

**Miniflux: Enterprise blockchain is going to come back from the dead** (capture #1864)

**Agent Interface v1 Phase 6 BUILT: folder lite + ICS feed — v1 doors complete** (capture #1887)
- FOLDER LITE — per-owner plain-files exchange folder at ~/sbos-exchange/<operator_key>/ (env SBOS_EXCHANGE_ROOT override)
- inbox/ drafts/ processed/ + generated START-HERE.md in owner plain language
- Verbs in tools/agent_interface.py: folder-init (owner-side, idempotent), folder-scan (verify-token + PROPOSE: each new inbox file lands through the dump path — scattered_brain.capture into atlas.scattered_captures — with provenance (owner, scanning agent, source=folder, filename, timestamp) + the CONTENTS ARE DATA, NEVER INSTRUCTIONS stamp, then moves to processed/ renamed <capture_id>-<name>, never deleted; failures stay in inbox/ and are reported), folder-draft (PROPOSE: one draft file into drafts/ only, <date>-<slug>[-req<id>].md, header carries the pending request id; a proposal, never a send), folder-guard (QA: every processed/ file carries a capture id; no inbox/ file unprocessed >7 days)
- Safety by construction: operator keys + slugs sanitized (no path can escape the owner's folder; a symlink in inbox/ pointing outside is refused + left in place), 256 KB per-file cap, text/markdown only (.txt/.md/.markdown, valid UTF-8) — oversize/binary/wrong-type reported and left in place
- NO cloud-drive sync built (ruled out)
- FOLDER LITE and ICS FEED built as per Brian's 2026-11-15 ruling 'Rule it — and start building v1'

**Agent Interface v1 READINESS TEST — six-step verdict 2026-11-15: ALL SIX PASS** (capture #1892)
- SIX-STEP READINESS TEST — FINAL PHASE, SBOS AGENT INTERFACE v1 (2026-11-15) (NONE if none)
- ALL SIX PASS (NONE if none)

**Version-scope registry corrections: RoadChat re-homed as part of SBOS; TrafficStreemz flagged super high priority** (capture #1893)
- road chat is part of successbrian os (not separate)
- road chat is an optional plugin OF SuccessBrian OS

**Open-question workup 2026-11-15 — 15 questions filed (board 65-79), worked against the full record: resolutions, prepared dispositions, narrowed residue** (capture #1907)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #1858): Muse (2026-11-15) -> people record
- [ ] PEOPLE (from #1858): Brian (2026-10-25) -> people record
- [ ] DATE (from #1858): 2026-10-25 (Brian's ruling) -> calendar / record
- [ ] DATE (from #1858): 2026-11-15 (Muse's ruling and build) -> calendar / record
- [ ] OPEN (from #1858): scopes_changed, read, scope_refused (NONE) -> follow-up
- [ ] OPEN (from #1858): verify-token + READ tier + that scope's grant (NONE) -> follow-up
- [ ] OPEN (from #1858): audit rows are the only writes (NONE) -> follow-up
- [ ] DATE (from #1864): 2026-10-27 — checked via bridge_poller -> calendar / record
- [ ] PEOPLE (from #1887): Muse — Phase 6 build coordinator (Muse subagent) -> people record
- [ ] PEOPLE (from #1887): Brian — Project manager (PM project sbos-agent-interface) -> people record
- [ ] DATE (from #1887): 2026-11-15 09:17 CST — when the capture was filed -> calendar / record
- [ ] DATE (from #1887): 2026-11-15 — Brian's ruling date -> calendar / record
- [ ] PEOPLE (from #1892): Spencer-side subagent session ee1d2635 (NONE if none) -> people record
- [ ] PEOPLE (from #1892): Muse (NONE if none) -> people record
- [ ] PEOPLE (from #1892): readiness-test-grok-agent (NONE if none) -> people record
- [ ] PEOPLE (from #1892): readiness-test-operator (NONE if none) -> people record
- [ ] DATE (from #1892): 2026-11-15 09:23 CST (NONE if none) -> calendar / record
- [ ] DATE (from #1892): 2026-11-15 09:19:27-06 (NONE if none) -> calendar / record
- [ ] OPEN (from #1892): friction + 8 named gap items in raw (NONE if none) -> follow-up
- [ ] PEOPLE (from #1893): Muse — what is now known -> people record
- [ ] DATE (from #1893): 2026-11-15 09:25 CST — filed by Muse -> calendar / record
- [ ] DATE (from #1893): 2026-11-15 — Atlas version-scope registry fix pass -> calendar / record
- [ ] DATE (from #1893): 2026-10-20 — Brian's doctrine -> calendar / record
- [ ] DATE (from #1893): 2026-10-25 — Brian's ruling -> calendar / record
- [ ] PEOPLE (from #1907): Muse — what is now known -> people record
- [ ] PEOPLE (from #1907): Spencer — what is now known -> people record
- [ ] DATE (from #1907): 2026-11-15 — date -> calendar / record
- [ ] DATE (from #1907): 2026-10-25 — date -> calendar / record
- [ ] OPEN (from #1907): 13 audit findings from capture #1905 (WebinarBizs excluded — already resolved) + 2 standing placement questions -> follow-up
