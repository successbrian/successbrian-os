# Ingest draft — job 293 (2026-11-19T07:46:57)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=293 captures=[2343, 2344] usage={'prompt_tokens': 583, 'completion_tokens': 140, 'total_tokens': 723, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 1237)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2343
FACTS:
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,183,186,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,475,

## CAPTURE 2344
FACTS:
- VPS node-zero offline ~2 days (successbrianvps.com down)
DECISIONS:
- Brian action needed (NONE if none)
PEOPLE:
- Muse — filed the capture (NONE if none)
DATES:
- 2026-11-17 10:09 CST — filed by Muse (NONE if none)
- 2026-11-16 23:42 CST — check 3 QA runs failing (NONE if none)
OPEN_ITEMS:
- Root cause of QA check 3 failing (NONE if none)
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the provided information, I can only see the decision flag for capture #2344, which indicates "Brian action needed (NONE if none)." Since no specific flags or decisions were detailed in your prompt beyond this single line, I'll provide a template response:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2343, #2344 — 2026-11-19T07:46:57

**[agent-cycle:altair] 138 QA checks failing** (capture #2343)
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,183,186,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,475,

**VPS node-zero offline ~2 days — successbrianvps.com down, needs Brian action** (capture #2344)
- VPS node-zero offline ~2 days (successbrianvps.com down)
- Brian action needed (NONE if none)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #2344): Muse — filed the capture (NONE if none) -> people record
- [ ] DATE (from #2344): 2026-11-17 10:09 CST — filed by Muse (NONE if none) -> calendar / record
- [ ] DATE (from #2344): 2026-11-16 23:42 CST — check 3 QA runs failing (NONE if none) -> calendar / record
- [ ] OPEN (from #2344): Root cause of QA check 3 failing (NONE if none) -> follow-up
