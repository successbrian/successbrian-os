# Ingest draft — job 937 (2026-11-27T14:23:38)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=937 captures=[3558, 3559, 3560, 3561, 3562, 3563] usage={'prompt_tokens': 719, 'completion_tokens': 450, 'total_tokens': 1169, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 2493)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 3558
FACTS:
- Brazil’s stock exchange is working with six major financial institutions on a real-backed stablecoin (NONE if none)
DECISIONS:
- NONE (NONE if none)
PEOPLE:
- NONE (NONE if none)
DATES:
- 2027 (launch date)
OPEN_ITEMS:
- NONE (NONE if none)
FLAGS:
- NONE (NONE if none)

## CAPTURE 3559
FACTS:
- Austria-supervised crypto firms report 20.4B euros in H1 trading volume (NONE)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-10-27 (checked via bridge_poller)
- NONE (from the raw text)
OPEN_ITEMS:
- NONE (unresolved thing)
FLAGS:
- NONE (contradiction / near-duplicate / needs a deeper look)

## CAPTURE 3560
FACTS:
- The seven-day moving average of Bitcoin’s supply profit/loss ratio hit an 11-year low (NONE if none)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-10-27 (checked via bridge_poller) (NONE if none)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 3561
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

## CAPTURE 3562
FACTS:
- (NONE)
DECISIONS:
- (NONE)
PEOPLE:
- (NONE)
DATES:
- 2026-11-27 — system processing
- 2026-10-25 — Brian's ruling
- 2026-11-27 07:10 CST — Brian directive
- 2026-11-27 07:32 CST — Muse filed
- 2026-11-27 ~07:10-07:40 CST — Census live
OPEN_ITEMS:
- (NONE)
FLAGS:
- (NONE)

## CAPTURE 3563
FACTS:
- failing_check_ids=3,37,63,64,133,142,146,189,191,192,201,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,283,284,285,288,291,292,293,294,295,324,336,338,342,343,352,397,401,419,421,422,423,424,430,437,439,442,454,458,472,475,480,497,502,508,509,510,522,533,545,546,571,573,595,596,597,614,615,616,617,618,634,637,675,682,684,685,722,738,745,752,799,800,801,802,815 (NONE if none)
DECISION

## Gamma deep pass (REAP verdict, verbatim)

Based on the provided flags and decisions, there is no actionable content to process. All flags are marked as "NONE" and all decisions are "NONE".

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #3558, #3559, #3560, #3561, #3562, #3563 — 2026-11-27T14:23:38

**Miniflux: Brazil’s stock exchange pushes stablecoin launch back to 2027** (capture #3558)
- Brazil’s stock exchange is working with six major financial institutions on a real-backed stablecoin (NONE if none)
- NONE (NONE if none)

**Miniflux: Austria-supervised crypto firms report 20.4B euros in H1 trading volume** (capture #3559)
- Austria-supervised crypto firms report 20.4B euros in H1 trading volume (NONE)

**Miniflux: Bitcoin supply metric hits 11-year low as new ‘capitulation’ signal arrives** (capture #3560)
- The seven-day moving average of Bitcoin’s supply profit/loss ratio hit an 11-year low (NONE if none)

**PROGRAM REGISTRY — exceptions 2026-11-27** (capture #3561)
- scheduler.py — probe log_mtime:/tmp/scheduler_watch.log returned nothing
- plan.py — probe log_mtime:/tmp/life_ops_weekly.log returned nothing
- anythingllm-weekly-restart.service — probe service_exit:anythingllm-weekly-restart.service returned nothing
- price-intel-scanner.service — probe service_exit:price-intel-scanner.service returned nothing
- token-collector.service — probe service_exit:token-collector.service returned nothing
- ingest_deadletter.py — probe log_mtime:/home/successbrian/logs/ingest-deadletter.log returned nothing
- scan_mailbox.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- grade_skills.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing
- extract_entities.py — probe log_mtime:/home/successbrian/logs/employment-daily-scan.log returned nothing

**Ingestion-completeness pass 2026-11-27: census of every intake stream, four machinery fixes, standing gauge QA 815** (capture #3562)
- (NONE)
- (NONE)

**[agent-cycle:altair] 108 QA checks failing** (capture #3563)
- failing_check_ids=3,37,63,64,133,142,146,189,191,192,201,226,227,228,229,230,231,232,233,234,235,236,237,238,239,240,242,250,252,253,254,255,256,257,258,259,260,261,267,271,274,278,280,283,284,285,288,291,292,293,294,295,324,336,338,342,343,352,397,401,419,421,422,423,424,430,437,439,442,454,458,472,475,480,497,502,508,509,510,522,533,545,546,571,573,595,596,597,614,615,616,617,618,634,637,675,682,684,685,722,738,745,752,799,800,801,802,815 (NONE if none)

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #3558): NONE (NONE if none) -> people record
- [ ] DATE (from #3558): 2027 (launch date) -> calendar / record
- [ ] OPEN (from #3558): NONE (NONE if none) -> follow-up
- [ ] DATE (from #3559): 2026-10-27 (checked via bridge_poller) -> calendar / record
- [ ] DATE (from #3559): NONE (from the raw text) -> calendar / record
- [ ] OPEN (from #3559): NONE (unresolved thing) -> follow-up
- [ ] DATE (from #3560): 2026-10-27 (checked via bridge_poller) (NONE if none) -> calendar / record
- [ ] DATE (from #3561): 2026-11-27 — program registry review -> calendar / record
- [ ] PEOPLE (from #3562): (NONE) -> people record
- [ ] DATE (from #3562): 2026-11-27 — system processing -> calendar / record
- [ ] DATE (from #3562): 2026-10-25 — Brian's ruling -> calendar / record
- [ ] DATE (from #3562): 2026-11-27 07:10 CST — Brian directive -> calendar / record
- [ ] DATE (from #3562): 2026-11-27 07:32 CST — Muse filed -> calendar / record
- [ ] DATE (from #3562): 2026-11-27 ~07:10-07:40 CST — Census live -> calendar / record
- [ ] OPEN (from #3562): (NONE) -> follow-up
