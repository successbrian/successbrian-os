# Ingest draft — job 963 (2026-11-27T18:35:49)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=963 captures=[3617, 3618, 3619, 3620] usage={'prompt_tokens': 534, 'completion_tokens': 243, 'total_tokens': 777, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3617
FACTS:
- Nvidia settles 2017-18 crypto-mining disclosure class action for $290M (filed 2026-11-24)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2017-18 — crypto-mining revenue surge
- 2026-11-24 — filing date
- 2026-11-27 16:31 CST — context timestamp
- 2026-10-25 — Brian's ruling timestamp
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3618
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 — what the capture was filed
- 2026-10-25 — Brian's ruling date
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3619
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

## CAPTURE 3620
FACTS:
- 642 captures/7d, triage dwell median 37m p90 77m, raw <1h, distill 1,040 outcomes/7d
- disposition stalls: 3,034 triaged-unruled (1,476 >14d), ruled 9/7d vs ~92/day inflow
DECISIONS:
- NONE
PEOPLE:
- Muse — what is now known
DATES:
- 2026-11-27 16:42 CST — filed by Muse
- 2026-11-27 16:34 CST — Brian's ruling
- 2026-11-27 ~16:35-17:05 CST — measured live on alpha
OPEN_ITEMS:
- disposition stalls: 3,034 triaged-unruled (1,476 >14d), ruled 9/7d vs ~92/day inflow
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3617, #3618, #3619, #3620 — 2026-11-27T18:35:49

**Nvidia settles 2017-18 crypto-mining disclosure class action for $290M (filed 2026-11-24)** (capture #3617)
- Nvidia settles 2017-18 crypto-mining disclosure class action for $290M (filed 2026-11-24)

**Sources for capture #3617 (Nvidia $290M settlement)** (capture #3618)

**PROGRAM REGISTRY — exceptions 2026-11-27** (capture #3619)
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

**FLOW STUDY 2026-11-27: four currents mapped; write-back format break + registry-sweep duplicate filings fixed; ruling bottleneck is the #1 constraint** (capture #3620)
- 642 captures/7d, triage dwell median 37m p90 77m, raw <1h, distill 1,040 outcomes/7d
- disposition stalls: 3,034 triaged-unruled (1,476 >14d), ruled 9/7d vs ~92/day inflow

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3617): 2017-18 — crypto-mining revenue surge -> calendar / record
- [ ] DATE (from #3617): 2026-11-24 — filing date -> calendar / record
- [ ] DATE (from #3617): 2026-11-27 16:31 CST — context timestamp -> calendar / record
- [ ] DATE (from #3617): 2026-10-25 — Brian's ruling timestamp -> calendar / record
- [ ] DATE (from #3618): 2026-11-27 — what the capture was filed -> calendar / record
- [ ] DATE (from #3618): 2026-10-25 — Brian's ruling date -> calendar / record
- [ ] DATE (from #3619): 2026-11-27 — filed -> calendar / record
- [ ] PEOPLE (from #3620): Muse — what is now known -> people record
- [ ] DATE (from #3620): 2026-11-27 16:42 CST — filed by Muse -> calendar / record
- [ ] DATE (from #3620): 2026-11-27 16:34 CST — Brian's ruling -> calendar / record
- [ ] DATE (from #3620): 2026-11-27 ~16:35-17:05 CST — measured live on alpha -> calendar / record
- [ ] OPEN (from #3620): disposition stalls: 3,034 triaged-unruled (1,476 >14d), ruled 9/7d vs ~92/day inflow -> follow-up
