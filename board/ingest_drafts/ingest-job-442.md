# Ingest draft — job 442 (2026-11-21T13:47:45)

PROVENANCE: engine=penny host=K11-ALPHA endpoint=http://127.0.0.1:11438/v1/chat/completions queue=penny job=442 captures=[2640, 2641, 2642, 2643, 2644, 2645, 2646] usage={'prompt_tokens': 438, 'completion_tokens': 227, 'total_tokens': 665, 'model': 'penny'}
GAMMA: gamma verdict landed (bus event 1512)

STATUS: DRAFT for verification. Nothing in this file has been applied to any live store. Filings land only when verified (Brian's approval discipline).

## Duplicates collapsed (deterministic)
- capture #2642 collapsed onto #2641 (same cluster/title)
- capture #2644 collapsed onto #2643 (same cluster/title)
- capture #2645 collapsed onto #2641 (same cluster/title)

## Sweep extraction (model output, verbatim)

## CAPTURE 2640
FACTS:
- Tesla M40 24GB PG600 GPU (second card - one dual unit) at $182.00 (need #44)
DECISIONS:
- Price lead, not a find, until documented health >90% exists.
PEOPLE:
- alpha2018 — what is now known
DATES:
- 2026-10-23 — recent actual sold
- 2026-10-12 — recent actual sold
- 2026-10-10 — recent actual sold
- 2026-08-04 — sold evidence fetched
OPEN_ITEMS:
- Drive health verification needed
FLAGS:
- STALE sold evidence (needs a deeper look)

## CAPTURE 2641
FACTS:
- p5_hourly.sh — last proof 57525m ago, cadence allows 9000m (log_mtime:/home/successbrian/logs/vera-p5.log)
- secrets_weekly_scan.sh — last proof 25453m ago, cadence allows 20520m (log_mtime:/home/successbrian/logs/secrets/weekly-cron.log)
- golden_eval.py — probe log_mtime:/home/successbrian/logs/golden-eval.log returned nothing
- gamma_ping_rollup.py — probe log_mtime:/home/successbrian/logs/gamma_ping_rollup.log returned nothing
- weekly_pricing_pipeline.py — probe log_mtime:/var/log/dealsdesk-pricing.log returned nothing
- intel_scraper.py — probe log_mtime:/home/dealsdesk/logs/intel_scraper.log returned nothing
- llama-server-watchdog.sh — probe log_mtime:/var/log/llama-server-watchdog.log returned nothing
- check_knowledge_bridge.sh — last proof 176655m ago, cadence allows 3240m (log_mtime:/var/log/sbos/bridge-check.log)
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
- STALE entries are older than allowed cadence (needs a deeper look)

## CAPTURE 2643
FACTS:
- Tesla V100 32GB PCIe — alert line $663, move alert $50 (NONE)
- Intel Arc Pro B70 32GB — alert line $1049, move alert $150 (NONE)
- Tesla M40 24GB — no alert line (tracked for the $/GB comparison), move alert $25 (NONE)
- RTX A2000 12GB — no alert line (tracked for the $/GB comparison), move alert $25 (NONE)
DECISIONS:
- NONE
PEOPLE:
- TechMikeNY (NONE)
- Unix Surplus (NONE)
- component_scout (NONE)
- B&H (NONE)
- Newegg (NONE)
- ASRock Creator (NONE)
DATES:
- 2026-11-19 (Capture date)
- 2026-11-12 (Cheapest Tesla V100 32GB PCIe date)
- 2026-10-28 (Baseline-handover date for Intel Arc Pro B70 32GB)
- 2026-10-27 (Cheapest Intel Arc Pro B70 32GB date)
OPEN_ITEMS:
- Tesla M40 24GB — no in-stock reading on record (NONE)
- RTX A2000 12GB — no in-stock reading on record (NONE)
FLAGS:
- NONE

## CAPTURE 2646
FACTS:
- /etc/cron.d/intel_scraper_daily + travel_intel_monitor gained the missing user field (successbrian), perms 600 — intel_scraper ran first time ever, 52 intel items inserted
- dealsdesk-pricing + llama-server-watchdog redirects moved from unwritable /var/log to ~/logs — pricing pipeline completed (83 components, 172.6s), watchdog ran full cycle and correctly declined to start llama
DECISIONS:
- test run and fix 2026-11-19 21:34 CST
PEOPLE:
- Muse — chat discovery dump to the Intel Bridge
- Brian — ruling 2026-10-25
DATES:
- 2026-11-19 21:44 CST — filed by Muse
- 2026-11-19 21:34 CST — Brian's ruling
OPEN_ITEMS:
- NONE
FLAGS:
- NONE

## Gamma deep pass (REAP verdict, verbatim)

Here’s the short verdict:

## Draft AnythingLLM addendum (ready to embed after verification)

### Ingested captures #2640, #2641, #2642, #2643, #2644, #2645, #2646 — 2026-11-21T13:47:45

**DealsDesk scout UNDER TARGET: Tesla M40 24GB PG600 GPU (second card - one dual unit) at $182.00 (need #44)** (capture #2640)
- Tesla M40 24GB PG600 GPU (second card - one dual unit) at $182.00 (need #44)
- Price lead, not a find, until documented health >90% exists.

**PROGRAM REGISTRY — exceptions 2026-11-19** (capture #2641)
- p5_hourly.sh — last proof 57525m ago, cadence allows 9000m (log_mtime:/home/successbrian/logs/vera-p5.log)
- secrets_weekly_scan.sh — last proof 25453m ago, cadence allows 20520m (log_mtime:/home/successbrian/logs/secrets/weekly-cron.log)
- golden_eval.py — probe log_mtime:/home/successbrian/logs/golden-eval.log returned nothing
- gamma_ping_rollup.py — probe log_mtime:/home/successbrian/logs/gamma_ping_rollup.log returned nothing
- weekly_pricing_pipeline.py — probe log_mtime:/var/log/dealsdesk-pricing.log returned nothing
- intel_scraper.py — probe log_mtime:/home/dealsdesk/logs/intel_scraper.log returned nothing
- llama-server-watchdog.sh — probe log_mtime:/var/log/llama-server-watchdog.log returned nothing
- check_knowledge_bridge.sh — last proof 176655m ago, cadence allows 3240m (log_mtime:/var/log/sbos/bridge-check.log)
- travel_intel_monitor.py — probe log_mtime:/home/successbrian/logs/travel_intel_monitor.log returned nothing
- lyra-15min-health.service — probe service_exit:lyra-15min-health.service returned nothing

**GPU price watch — 2026-11-19 (DealsDesk)** (capture #2643)
- Tesla V100 32GB PCIe — alert line $663, move alert $50 (NONE)
- Intel Arc Pro B70 32GB — alert line $1049, move alert $150 (NONE)
- Tesla M40 24GB — no alert line (tracked for the $/GB comparison), move alert $25 (NONE)
- RTX A2000 12GB — no alert line (tracked for the $/GB comparison), move alert $25 (NONE)

**Test-run-and-fix: frictions #56-#59 repaired, registry exceptions 11 -> 2** (capture #2646)
- /etc/cron.d/intel_scraper_daily + travel_intel_monitor gained the missing user field (successbrian), perms 600 — intel_scraper ran first time ever, 52 intel items inserted
- dealsdesk-pricing + llama-server-watchdog redirects moved from unwritable /var/log to ~/logs — pricing pipeline completed (83 components, 172.6s), watchdog ran full cycle and correctly declined to start llama
- test run and fix 2026-11-19 21:34 CST

## Proposed record updates (apply only after verification)
- [ ] PEOPLE (from #2640): alpha2018 — what is now known -> people record
- [ ] DATE (from #2640): 2026-10-23 — recent actual sold -> calendar / record
- [ ] DATE (from #2640): 2026-10-12 — recent actual sold -> calendar / record
- [ ] DATE (from #2640): 2026-10-10 — recent actual sold -> calendar / record
- [ ] DATE (from #2640): 2026-08-04 — sold evidence fetched -> calendar / record
- [ ] OPEN (from #2640): Drive health verification needed -> follow-up
- [ ] DATE (from #2641): 2026-11-19 -> calendar / record
- [ ] PEOPLE (from #2643): TechMikeNY (NONE) -> people record
- [ ] PEOPLE (from #2643): Unix Surplus (NONE) -> people record
- [ ] PEOPLE (from #2643): component_scout (NONE) -> people record
- [ ] PEOPLE (from #2643): B&H (NONE) -> people record
- [ ] PEOPLE (from #2643): Newegg (NONE) -> people record
- [ ] PEOPLE (from #2643): ASRock Creator (NONE) -> people record
- [ ] DATE (from #2643): 2026-11-19 (Capture date) -> calendar / record
- [ ] DATE (from #2643): 2026-11-12 (Cheapest Tesla V100 32GB PCIe date) -> calendar / record
- [ ] DATE (from #2643): 2026-10-28 (Baseline-handover date for Intel Arc Pro B70 32GB) -> calendar / record
- [ ] DATE (from #2643): 2026-10-27 (Cheapest Intel Arc Pro B70 32GB date) -> calendar / record
- [ ] OPEN (from #2643): Tesla M40 24GB — no in-stock reading on record (NONE) -> follow-up
- [ ] OPEN (from #2643): RTX A2000 12GB — no in-stock reading on record (NONE) -> follow-up
- [ ] PEOPLE (from #2646): Muse — chat discovery dump to the Intel Bridge -> people record
- [ ] PEOPLE (from #2646): Brian — ruling 2026-10-25 -> people record
- [ ] DATE (from #2646): 2026-11-19 21:44 CST — filed by Muse -> calendar / record
- [ ] DATE (from #2646): 2026-11-19 21:34 CST — Brian's ruling -> calendar / record
