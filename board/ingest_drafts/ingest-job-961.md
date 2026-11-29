# Ingest draft — job 961 (2026-11-27T18:25:06)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=961 captures=[3610, 3611, 3612, 3613] usage={'prompt_tokens': 767, 'completion_tokens': 152, 'total_tokens': 919, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3610
FACTS:
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
- ingest_deadletter.py — probe log_mtime:/home/successbrian/logs/ingest-deadletter.log returned nothing
- scan_mailbox.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- grade_skills.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- extract_entities.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- Knowledge index backup — probe log_mtime:~/backups/knowledge-index/ returned nothing
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 — filed
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3611
FACTS:
- failing_check_ids=3,63,64,133,142,146,191,192,195,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,278,280,283,284,285,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,401,421,422,423,424,430,439,454,458,475,480,497,502,571,573,595,596,597,614,616,617,618,634,675,677,684,685,738,745,752,799,800,802,815
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-

## CAPTURE 3612
FACTS:
- CHALLENGE_FACTORY_OK (42/42)
DECISIONS:
- NONE
PEOPLE:
- Muse — filed by
- Spencer — cycle #1125
DATES:
- 2026-11-27 — 16:08 CST (filed by Muse)
- 2026-11-27 — 16:05 CST (Spencer cycle)
- 2026-11-13 — build time (challenge created)
OPEN_ITEMS:
- Pilot row intact: 5 days, consult prize, refer 2/4, flag
FLAGS:
- NONE

## CAPTURE 3613
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 — judgement for order hour
- 2026-11-15 — DO THIS ONE FIRST
- 2026-11-17 — DO THIS ONE FIRST
- 2026-11-27 15:41 — oldest filed
OPEN_ITEMS:
- [pm_step#62] Brian to rule: fragment-pipeline pilot — pick one source family for the end-to-end build (design in AnythingLLM workspace fragment-pipeline)
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3610, #3611, #3612, #3613 — 2026-11-27T18:25:06

**PROGRAM REGISTRY — exceptions 2026-11-27** (capture #3610)
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
- ingest_deadletter.py — probe log_mtime:/home/successbrian/logs/ingest-deadletter.log returned nothing
- scan_mailbox.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- grade_skills.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- extract_entities.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- Knowledge index backup — probe log_mtime:~/backups/knowledge-index/ returned nothing

**Spencer cycle: 103 QA checks failing** (capture #3611)
- failing_check_ids=3,63,64,133,142,146,191,192,195,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,278,280,283,284,285,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,352,401,421,422,423,424,430,439,454,458,475,480,497,502,571,573,595,596,597,614,616,617,618,634,675,677,684,685,738,745,752,799,800,802,815

**Improvement 29 (B14b-1 Challenge Factory) verification PARTIAL — zero live use in 14 days** (capture #3612)
- CHALLENGE_FACTORY_OK (42/42)

**FIRST NEXT 2026-11-27 — DO THIS ONE FIRST: FIRST NEXT 2026-11-15 — DO THIS ONE FIRST: Drive Sat Sep 26 Crew2 12hr blast (7a** (capture #3613)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3610): 2026-11-27 — filed -> calendar / record
- [ ] DATE (from #3611): 2026-11- -> calendar / record
- [ ] PEOPLE (from #3612): Muse — filed by -> people record
- [ ] PEOPLE (from #3612): Spencer — cycle #1125 -> people record
- [ ] DATE (from #3612): 2026-11-27 — 16:08 CST (filed by Muse) -> calendar / record
- [ ] DATE (from #3612): 2026-11-27 — 16:05 CST (Spencer cycle) -> calendar / record
- [ ] DATE (from #3612): 2026-11-13 — build time (challenge created) -> calendar / record
- [ ] OPEN (from #3612): Pilot row intact: 5 days, consult prize, refer 2/4, flag -> follow-up
- [ ] DATE (from #3613): 2026-11-27 — judgement for order hour -> calendar / record
- [ ] DATE (from #3613): 2026-11-15 — DO THIS ONE FIRST -> calendar / record
- [ ] DATE (from #3613): 2026-11-17 — DO THIS ONE FIRST -> calendar / record
- [ ] DATE (from #3613): 2026-11-27 15:41 — oldest filed -> calendar / record
- [ ] OPEN (from #3613): [pm_step#62] Brian to rule: fragment-pipeline pilot — pick one source family for the end-to-end build (design in AnythingLLM workspace fragment-pipeline) -> follow-up
