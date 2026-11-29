# Ingest draft — job 1095 (2026-11-29T11:14:47)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=1095 captures=[3809, 3810] usage={'prompt_tokens': 745, 'completion_tokens': 245, 'total_tokens': 990, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3809
FACTS:
- failing_check_ids=3,63,64,133,142,146,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,278,280,283,284,285,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,352,397,401,421,423,424,430,437,439,454,458,475,480,502,509,571,573,595,596,597,614,616,617,618,634,675,677,681,684,685,745,790,794,799,800,802,815,822,830,831,832
DECISIONS:
- NONE
PEOPLE:
- Muse — filed the capture
- NONE
DATES:
- 2026-

## CAPTURE 3810
FACTS:
- check 681 runs: 11-21 pass, 11-22 pass, 11-23 pass, 11-24 pass, 11-26 fail (No Phase 1 report exists within 48h of 2026-11-14), 11-27 pass, 11-28 pass (engine_proofs reap+sonic, phase2_started, lane1 150 lane2 180), 11-29 10:31 fail (same reason)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-29 10:31 CST (check 681 fail)
- 2026-11-14 (date in fail reason)
OPEN_ITEMS:
- check 794/799 still failing (known pair, improvement row 97, due 2026-12-05)
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3809, #3810 — 2026-11-29T11:14:47

**Spencer cycle: 102 QA checks failing** (capture #3809)
- failing_check_ids=3,63,64,133,142,146,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,278,280,283,284,285,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,352,397,401,421,423,424,430,437,439,454,458,475,480,502,509,571,573,595,596,597,614,616,617,618,634,675,677,681,684,685,745,790,794,799,800,802,815,822,830,831,832

**RESOLUTION: QA check 681 (gamma-lead-enrichment queue-cleanup-sonic-reap) flaps — judgment fails to locate Phase 1 report it found days before** (capture #3810)
- check 681 runs: 11-21 pass, 11-22 pass, 11-23 pass, 11-24 pass, 11-26 fail (No Phase 1 report exists within 48h of 2026-11-14), 11-27 pass, 11-28 pass (engine_proofs reap+sonic, phase2_started, lane1 150 lane2 180), 11-29 10:31 fail (same reason)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #3809): Muse — filed the capture -> people record
- [ ] DATE (from #3809): 2026- -> calendar / record
- [ ] DATE (from #3810): 2026-11-29 10:31 CST (check 681 fail) -> calendar / record
- [ ] DATE (from #3810): 2026-11-14 (date in fail reason) -> calendar / record
- [ ] OPEN (from #3810): check 794/799 still failing (known pair, improvement row 97, due 2026-12-05) -> follow-up
