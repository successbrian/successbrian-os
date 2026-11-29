# Ingest draft — job 852 (2026-11-26T16:20:13)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=852 captures=[3426] usage={'prompt_tokens': 561, 'completion_tokens': 258, 'total_tokens': 819, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3426
FACTS:
- archive_stale.py — probe log_mtime:/tmp/archive_stale.log returned nothing
- build_pm_master_fragment.py — probe log_mtime:/tmp/pm-master-fragment.log returned nothing
- gap_watch.py — probe log_mtime:/tmp/gap_watch.log returned nothing
- gap_watch.py — probe log_mtime:/tmp/gap_watch.log returned nothing
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- watch.py — probe log_mtime:/tmp/personal_os_watch.log returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-26 — program registry exceptions
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3426 — 2026-11-26T16:20:13

**PROGRAM REGISTRY — exceptions 2026-11-26** (capture #3426)
- archive_stale.py — probe log_mtime:/tmp/archive_stale.log returned nothing
- build_pm_master_fragment.py — probe log_mtime:/tmp/pm-master-fragment.log returned nothing
- gap_watch.py — probe log_mtime:/tmp/gap_watch.log returned nothing
- gap_watch.py — probe log_mtime:/tmp/gap_watch.log returned nothing
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- watch.py — probe log_mtime:/tmp/personal_os_watch.log returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3426): 2026-11-26 — program registry exceptions -> calendar / record
