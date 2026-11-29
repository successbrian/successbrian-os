# Ingest draft — job 995 (2026-11-28T06:23:52)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=995 captures=[3666] usage={'prompt_tokens': 653, 'completion_tokens': 350, 'total_tokens': 1003, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3666
FACTS:
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- govdeals-scout.service — probe service_exit:govdeals-scout.service returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
- scan_mailbox.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- grade_skills.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- extract_entities.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- Knowledge index backup — probe log_mtime:~/backups/knowledge-index/ returned nothing
- Publish register sync (SBOS blog) — probe qa:342,343 returned nothing
- Goal cycle-review producer — probe qa:422 returned nothing
- Goal completion census — probe qa:goal-engine/completion-census-fresh returned nothing
- Intel registry RSS fetcher — probe qa:738 returned nothing
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-28 — filed by tools/pm/program_registry_sweep.py on alpha
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3666 — 2026-11-28T06:23:52

**PROGRAM REGISTRY — exceptions 2026-11-28** (capture #3666)
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- govdeals-scout.service — probe service_exit:govdeals-scout.service returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
- scan_mailbox.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- grade_skills.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- extract_entities.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- Knowledge index backup — probe log_mtime:~/backups/knowledge-index/ returned nothing
- Publish register sync (SBOS blog) — probe qa:342,343 returned nothing
- Goal cycle-review producer — probe qa:422 returned nothing
- Goal completion census — probe qa:goal-engine/completion-census-fresh returned nothing
- Intel registry RSS fetcher — probe qa:738 returned nothing

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3666): 2026-11-28 — filed by tools/pm/program_registry_sweep.py on alpha -> calendar / record
