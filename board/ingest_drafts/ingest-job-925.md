# Ingest draft — job 925 (2026-11-27T09:49:19)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=925 captures=[2323, 2324, 2325, 2326, 2327, 2329, 2330, 2331] usage={'prompt_tokens': 744, 'completion_tokens': 59, 'total_tokens': 803, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 2442)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Duplicates collapsed (deterministic)
- capture #2330 collapsed onto #2327 (same cluster/title)

## Sweep extraction (model output, verbatim)

## CAPTURE 2323
FACTS:
- Four Democratic senators asked who would be responsible for tokenized shares transferred outside regulated platforms and whether the SEC could freeze or recover those tokens. (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE — what is now known
DATES:
- 2026-11-01 (NONE if none)
OPEN_ITEMS:
- NONE (NONE if none)
FLAGS:
- NONE

## CAPTURE 2324
FACTS:
- BlackRock’s Bitcoin ETF ended 11 sessions of withdrawals totaling $2.35 billion (NONE)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-01 (checked via bridge_poller) (checked 2026-10-27 via bridge_poller)
OPEN_ITEMS:
- CryptoQuant says one day of inflows is too early to signal a recovery (NONE)
FLAGS:
- NONE

## CAPTURE 2325
FACTS:
- Bitcoin short-term holders’ onchain spending notched the largest proportion of realized losses since February after BTC/USD dropped to $62,000.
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

## CAPTURE 2326
FACTS:
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,

## CAPTURE 2327
FACTS:
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,475,

## CAPTURE 2329
FACTS:
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,300,301,302,303,304,306,307,308,309,310,311,324,336,338,342,343,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,475,477,

## CAPTURE 2331
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-17 — top of the hour
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Based on the provided information, there is only one flag: a duplicate capture (ID 2330) that was collapsed deterministically. There are no other flagged items, decisions, or text content provided in the prompt.

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2323, #2324, #2325, #2326, #2327, #2329, #2330, #2331 — 2026-11-27T09:49:19

**Miniflux: US senators seek SEC answers on tokenized stock money laundering risks** (capture #2323)
- Four Democratic senators asked who would be responsible for tokenized shares transferred outside regulated platforms and whether the SEC could freeze or recover those tokens. (NONE if none)

**Miniflux: BlackRock’s Bitcoin ETF snaps $2.35B outflow streak amid extreme fear** (capture #2324)
- BlackRock’s Bitcoin ETF ended 11 sessions of withdrawals totaling $2.35 billion (NONE)

**Miniflux: Bitcoin realized loss metric beats June high as open interest eyes 2-year low** (capture #2325)
- Bitcoin short-term holders’ onchain spending notched the largest proportion of realized losses since February after BTC/USD dropped to $62,000.

**[agent-cycle:altair] 138 QA checks failing** (capture #2326)
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,

**[agent-cycle:ceo] 137 QA checks failing** (capture #2327)
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,475,

**Spencer cycle: 136 QA checks failing** (capture #2329)
- failing_check_ids=3,7,63,64,68,133,136,139,141,142,144,146,181,183,186,189,191,192,195,201,205,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,281,282,283,284,285,286,287,288,291,292,293,294,295,296,300,301,302,303,304,306,307,308,309,310,311,324,336,338,342,343,352,389,397,401,419,421,422,423,424,430,437,439,442,453,454,455,457,458,460,463,466,470,471,472,474,475,477,

**HOURLY ORDER 2026-11-17 08:00 — priority resort** (capture #2331)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #2323): NONE — what is now known -> people record
- [ ] DATE (from #2323): 2026-11-01 (NONE if none) -> calendar / record
- [ ] OPEN (from #2323): NONE (NONE if none) -> follow-up
- [ ] DATE (from #2324): 2026-11-01 (checked via bridge_poller) (checked 2026-10-27 via bridge_poller) -> calendar / record
- [ ] OPEN (from #2324): CryptoQuant says one day of inflows is too early to signal a recovery (NONE) -> follow-up
- [ ] DATE (from #2325): 2026-10-27 — checked via bridge_poller -> calendar / record
- [ ] DATE (from #2331): 2026-11-17 — top of the hour -> calendar / record
