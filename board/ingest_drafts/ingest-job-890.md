# Ingest draft — job 890 (2026-11-27T03:50:12)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=890 captures=[3501, 3502, 3503] usage={'prompt_tokens': 557, 'completion_tokens': 254, 'total_tokens': 811, 'model': 'penny'}
GAMMA: not fired (no flags, no decisions — sweep stands alone)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3501
FACTS:
- ESMA to overhaul EU’s MiCA crypto register in 2027 (NONE)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2027 — when the overhaul will happen
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3502
FACTS:
- $1.37B court judgment (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NovaTech founders — what is now known
DATES:
- August 2025 — default ruling
- 2026-10-27 — checked via bridge_poller
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3503
FACTS:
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
- 2026-11-27 — program registry review
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3501, #3502, #3503 — 2026-11-27T03:50:12

**Miniflux: ESMA to overhaul EU’s MiCA crypto register in 2027** (capture #3501)
- ESMA to overhaul EU’s MiCA crypto register in 2027 (NONE)

**Miniflux: New York AG secures $1.37B court judgment against NovaTech founders** (capture #3502)
- $1.37B court judgment (NONE if none)

**PROGRAM REGISTRY — exceptions 2026-11-27** (capture #3503)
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

## Proposed record updates (apply only after verification)
- [ ] DATE (from #3501): 2027 — when the overhaul will happen -> calendar / record
- [ ] PEOPLE (from #3502): NovaTech founders — what is now known -> people record
- [ ] DATE (from #3502): August 2025 — default ruling -> calendar / record
- [ ] DATE (from #3502): 2026-10-27 — checked via bridge_poller -> calendar / record
- [ ] DATE (from #3503): 2026-11-27 — program registry review -> calendar / record
