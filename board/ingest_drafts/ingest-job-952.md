# Ingest draft — job 952 (2026-11-27T16:33:38)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=952 captures=[3588] usage={'prompt_tokens': 568, 'completion_tokens': 268, 'total_tokens': 836, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3588
FACTS:
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- mavity.service — probe service_exit:mavity.service returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
- ingest_deadletter.py — probe log_mtime:/home/successbrian/logs/ingest-deadletter.log returned nothing
- scan_mailbox.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- grade_skills.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- extract_entities.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-27 — NO PROOF
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3588 — 2026-11-27T16:33:38

**PROGRAM REGISTRY — exceptions 2026-11-27** (capture #3588)
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- mavity.service — probe service_exit:mavity.service returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
- ingest_deadletter.py — probe log_mtime:/home/successbrian/logs/ingest-deadletter.log returned nothing
- scan_mailbox.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- grade_skills.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- extract_entities.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3588): 2026-11-27 — NO PROOF -> calendar / record
