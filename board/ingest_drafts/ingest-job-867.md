# Ingest draft — job 867 (2026-11-26T20:50:35)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=867 captures=[3447, 3448] usage={'prompt_tokens': 791, 'completion_tokens': 450, 'total_tokens': 1241, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3447
FACTS:
- archive_stale.py — probe log_mtime:/tmp/archive_stale.log returned nothing
- build_pm_master_fragment.py — probe log_mtime:/tmp/pm-master-fragment.log returned nothing
- gap_watch.py — probe log_mtime:/tmp/gap_watch.log returned nothing
- gap_watch.py — probe log_mtime:/tmp/gap_watch.log returned nothing
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- watch.py — probe log_mtime:/tmp/personal_os_watch.log returned nothing
- mavity.service — probe service_exit:mavity.service returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-26 — program registry review
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3448
FACTS:
- failing_check_ids=3,37,63,64,133,142,146,191,192,195,201,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,283,284,285,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,344,352,391,397,401,419,421,422,423,424,430,437,439,442,454,458,472,475,480,497,503,508,509,510,522,532,533,545,546,547,571,573,595,596,597,614,615,616,61

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3447, #3448 — 2026-11-26T20:50:35

**PROGRAM REGISTRY — exceptions 2026-11-26** (capture #3447)
- archive_stale.py — probe log_mtime:/tmp/archive_stale.log returned nothing
- build_pm_master_fragment.py — probe log_mtime:/tmp/pm-master-fragment.log returned nothing
- gap_watch.py — probe log_mtime:/tmp/gap_watch.log returned nothing
- gap_watch.py — probe log_mtime:/tmp/gap_watch.log returned nothing
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- watch.py — probe log_mtime:/tmp/personal_os_watch.log returned nothing
- mavity.service — probe service_exit:mavity.service returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing

**[agent-cycle:altair] 126 QA checks failing** (capture #3448)
- failing_check_ids=3,37,63,64,133,142,146,191,192,195,201,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,283,284,285,288,291,292,293,294,295,296,299,300,301,302,303,304,305,306,307,308,309,310,311,324,336,338,342,343,344,352,391,397,401,419,421,422,423,424,430,437,439,442,454,458,472,475,480,497,503,508,509,510,522,532,533,545,546,547,571,573,595,596,597,614,615,616,61

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3447): 2026-11-26 — program registry review -> calendar / record
