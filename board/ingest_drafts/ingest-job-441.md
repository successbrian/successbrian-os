# Ingest draft — job 441 (2026-11-21T12:49:07)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=441 captures=[2632, 2633, 2634, 2635, 2636, 2637, 2638, 2639] usage={'prompt_tokens': 370, 'completion_tokens': 65, 'total_tokens': 435, 'model': 'penny'}
GAMMA: gamma verdict not landed within 600s (bus event 1511 dispatched; draft proceeds without it)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Sweep extraction (model output, verbatim)

## CAPTURE 2632
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-12 — overdue_relevance
- 2026-11-12 19:56 CST — REAP 150B deep pass dispatched
- 2026-11-19 — #2546 FIRST NEXT
- 2026-11-18 — #2432 FIRST NEXT
- 2026-11-17 — #2280 FIRST NEXT
- 2026-11-16 — #2270 FIRST NEXT
- 2026-11-14 — #2270 FIRST NEXT
OPEN_ITEMS:
- NONE
FLAGS:
- NEEDS A DEEPER LOOK (due to contradictions and near-duplicates in the first few items)

## CAPTURE 2633
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-12 — target_date
- 2026-11-12 19:56 CST — stack tier 1 timestamp
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 2634
FACTS:
- NONE
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-12 — target_date
- 2026-11-12 19:56 CST — bus event timestamp
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

=== CAPTURE #2634: RESEARCH (overdue 9d): Substack: APPROVE Fire Country x Sheriff Country crossover article ===

## CAPTURE 2635
FACTS:
- p5_hourly.sh — last proof 57518m ago, cadence allows 9000m (log_mtime:/home/successbrian/logs/vera-p5.log)
- secrets_weekly_scan.sh — last proof 25446m ago, cadence allows 20520m (log_mtime:/home/successbrian/logs/secrets/weekly-cron.log)
- golden_eval.py — probe log_mtime:/home/successbrian/logs/golden-eval.log returned nothing
- gamma_ping_rollup.py — probe log_mtime:/home/successbrian/logs/gamma_ping_rollup.log returned nothing
- weekly_pricing_pipeline.py — probe log_mtime:/var/log/dealsdesk-pricing.log returned nothing
- intel_scraper.py — probe log_mtime:/home/dealsdesk/logs/intel_scraper.log returned nothing
- llama-server-watchdog.sh — probe log_mtime:/var/log/llama-server-watchdog.log returned nothing
- check_knowledge_bridge.sh — last proof 176648m ago, cadence allows 3240m (log_mtime:/var/log/sbos/bridge-check.log)
- travel_intel_monitor.py — probe log_mtime:/home/successbrian/logs/travel_intel_monitor.log returned nothing
- lyra-15min-health.service — probe service_exit:lyra-15min-health.service returned nothing
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-19
OPEN_ITEMS:
- NONE
FLAGS:
- STALE entries have duplicate logs (p5_hourly.sh, check_knowledge_bridge.sh) (NONE if none)

## CAPTURE 2636
FACTS:
- Design + as-built doc: ~/workspace/builds/intended-function-registry-design-2026-11-19.md (NONE if none)
DECISIONS:
- Track what software is supposed to do and check regularly that it is doing it, especially after code updates (NONE if none)
PEOPLE:
- Brian (NONE if none)
- Muse (NONE if none)
DATES:
- 2026-11-19 21:25 CST (NONE if none)
- 2026-11-19 21:15 CST (NONE if none)
- 2026-10-25 (NONE if none)
OPEN_ITEMS:
- Bind output-table probes for the seven-fix areas (NONE if none)
- Work down the 122 UNKNOWN stated jobs (NONE if none)
FLAGS:
- NONE (NONE if none)

## CAPTURE 2637
FACTS:
- DeepWiki cloud cannot export its wiki (Cognition help center) — bonus layer for the public repo only, never the store.
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-19 — when the study was filed
- 2026-11-19 — when Brian ordered the study
- 2026-10-25 — when Brian ruled on the matter
OPEN_ITEMS:
- Litho/Terrain, Mintlify, Swimm, spec-driven implementation and improvement within SuccessBrian OS.
FLAGS:
- NONE

## CAPTURE 2638
FACTS:
- /etc/cron.d/intel_scraper_daily (friction #56)
- /etc/cron.d/travel_intel_monitor (friction #56)
- intel_scraper.py (daily) (friction #56)
- travel_intel_monitor.py (Mon/Fri) (friction #56)
- weekly_pricing_pipeline (Sun) (friction #57)
- llama-server-watchdog (hourly) (friction #57)
- lyra-15min-health.timer (friction #58)
- vera p5_hourly log 0 bytes (friction #59)
- check_knowledge_bridge (friction #59)
- secrets_weekly_scan (friction #59)
- worker_heartbeats (friction #60)
- 7+ watchdog mechanisms (friction #61)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-10-22 (friction #58)
- 2026-10-10 (friction #59)
- 2026-07-20 (friction #59)
- 2026-11-19 (filed by Muse)
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## CAPTURE 2639
FACTS:
- PROBE STALE (not run in 48h)
DECISIONS:
- NONE
PEOPLE:
- NONE
DATES:
- 2026-11-19
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2632, #2633, #2634, #2635, #2636, #2637, #2638, #2639 — 2026-11-21T12:49:07

**RESEARCH (overdue 54d): Drive Sat Sep 26 Crew2 12hr blast (7am-7pm CDT)** (capture #2632)

**RESEARCH (overdue 28d): Intel check: Dean Devlin Doctor Who tender standing** (capture #2633)

**RESEARCH (overdue 9d): Substack: APPROVE Fire Country x Sheriff Country crossover article** (capture #2634)

**PROGRAM REGISTRY — exceptions 2026-11-19** (capture #2635)
- p5_hourly.sh — last proof 57518m ago, cadence allows 9000m (log_mtime:/home/successbrian/logs/vera-p5.log)
- secrets_weekly_scan.sh — last proof 25446m ago, cadence allows 20520m (log_mtime:/home/successbrian/logs/secrets/weekly-cron.log)
- golden_eval.py — probe log_mtime:/home/successbrian/logs/golden-eval.log returned nothing
- gamma_ping_rollup.py — probe log_mtime:/home/successbrian/logs/gamma_ping_rollup.log returned nothing
- weekly_pricing_pipeline.py — probe log_mtime:/var/log/dealsdesk-pricing.log returned nothing
- intel_scraper.py — probe log_mtime:/home/dealsdesk/logs/intel_scraper.log returned nothing
- llama-server-watchdog.sh — probe log_mtime:/var/log/llama-server-watchdog.log returned nothing
- check_knowledge_bridge.sh — last proof 176648m ago, cadence allows 3240m (log_mtime:/var/log/sbos/bridge-check.log)
- travel_intel_monitor.py — probe log_mtime:/home/successbrian/logs/travel_intel_monitor.log returned nothing
- lyra-15min-health.service — probe service_exit:lyra-15min-health.service returned nothing

**Intended-function registry BUILT in Lyra/SBOS (Brian 2026-11-19)** (capture #2636)
- Design + as-built doc: ~/workspace/builds/intended-function-registry-design-2026-11-19.md (NONE if none)
- Track what software is supposed to do and check regularly that it is doing it, especially after code updates (NONE if none)

**Study: agentic documentation systems inside SBOS — Litho + fleet models recommended, pilot slice costs $0** (capture #2637)
- DeepWiki cloud cannot export its wiki (Cognition help center) — bonus layer for the public repo only, never the store.

**Dig 2026-11-19 (other systems): six silent-death findings beyond the seven-fix areas** (capture #2638)
- /etc/cron.d/intel_scraper_daily (friction #56)
- /etc/cron.d/travel_intel_monitor (friction #56)
- intel_scraper.py (daily) (friction #56)
- travel_intel_monitor.py (Mon/Fri) (friction #56)
- weekly_pricing_pipeline (Sun) (friction #57)
- llama-server-watchdog (hourly) (friction #57)
- lyra-15min-health.timer (friction #58)
- vera p5_hourly log 0 bytes (friction #59)
- check_knowledge_bridge (friction #59)
- secrets_weekly_scan (friction #59)
- worker_heartbeats (friction #60)
- 7+ watchdog mechanisms (friction #61)

**RULINGS CENSUS — exceptions 2026-11-19** (capture #2639)
- PROBE STALE (not run in 48h)

## Proposed record updates (apply only after verification)
- [ ] DATE (from #2632): 2026-11-12 — overdue_relevance -> calendar / record
- [ ] DATE (from #2632): 2026-11-12 19:56 CST — REAP 150B deep pass dispatched -> calendar / record
- [ ] DATE (from #2632): 2026-11-19 — #2546 FIRST NEXT -> calendar / record
- [ ] DATE (from #2632): 2026-11-18 — #2432 FIRST NEXT -> calendar / record
- [ ] DATE (from #2632): 2026-11-17 — #2280 FIRST NEXT -> calendar / record
- [ ] DATE (from #2632): 2026-11-16 — #2270 FIRST NEXT -> calendar / record
- [ ] DATE (from #2632): 2026-11-14 — #2270 FIRST NEXT -> calendar / record
- [ ] DATE (from #2633): 2026-11-12 — target_date -> calendar / record
- [ ] DATE (from #2633): 2026-11-12 19:56 CST — stack tier 1 timestamp -> calendar / record
- [ ] DATE (from #2634): 2026-11-12 — target_date -> calendar / record
- [ ] DATE (from #2634): 2026-11-12 19:56 CST — bus event timestamp -> calendar / record
- [ ] DATE (from #2635): 2026-11-19 -> calendar / record
- [ ] PEOPLE (from #2636): Brian (NONE if none) -> people record
- [ ] PEOPLE (from #2636): Muse (NONE if none) -> people record
- [ ] DATE (from #2636): 2026-11-19 21:25 CST (NONE if none) -> calendar / record
- [ ] DATE (from #2636): 2026-11-19 21:15 CST (NONE if none) -> calendar / record
- [ ] DATE (from #2636): 2026-10-25 (NONE if none) -> calendar / record
- [ ] OPEN (from #2636): Bind output-table probes for the seven-fix areas (NONE if none) -> follow-up
- [ ] OPEN (from #2636): Work down the 122 UNKNOWN stated jobs (NONE if none) -> follow-up
- [ ] DATE (from #2637): 2026-11-19 — when the study was filed -> calendar / record
- [ ] DATE (from #2637): 2026-11-19 — when Brian ordered the study -> calendar / record
- [ ] DATE (from #2637): 2026-10-25 — when Brian ruled on the matter -> calendar / record
- [ ] OPEN (from #2637): Litho/Terrain, Mintlify, Swimm, spec-driven implementation and improvement within SuccessBrian OS. -> follow-up
- [ ] DATE (from #2638): 2026-10-22 (friction #58) -> calendar / record
- [ ] DATE (from #2638): 2026-10-10 (friction #59) -> calendar / record
- [ ] DATE (from #2638): 2026-07-20 (friction #59) -> calendar / record
- [ ] DATE (from #2638): 2026-11-19 (filed by Muse) -> calendar / record
- [ ] DATE (from #2639): 2026-11-19 -> calendar / record
