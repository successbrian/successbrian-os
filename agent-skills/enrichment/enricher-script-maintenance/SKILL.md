---
name: enricher-script-maintenance
description: Maintain enrichment scripts, fix SQL, service issues.
category: enrichment
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


## When to use
When enrichment scripts (Vera Enricher, Maigret Enricher, etc.) are inactive, failing, or not processing tasks despite pending work.

## Steps
1. Check service status: `systemctl status <service-name>`
2. Examine logs: `journalctl -u <service-name> --since "1 hour ago"`
3. Verify pending tasks in the database:
   ```sql
   SELECT COUNT(*) FROM people.tasks WHERE task_type IN ('<task_type1>', '<task_type2>') AND status='pending';
   ```
4. For Maigret Enricher, look for duplicate `sql(f\"\"\"` patterns causing syntax errors.
5. If duplicate SQL calls found, edit the script to keep only one call per operation.
6. Reload systemd daemon (if possible) and restart the service.
7. Confirm the service is processing tasks and updating relevant timestamps (e.g., `maigret_date`, `vera_date`).
8. Applied duplicate SQL fix to Maigret Enricher in session 2026-09-03, resolving syntax errors and enabling task processing.

## Pitfalls
- Do not confuse an empty task queue with a service failure; Vera Enricher exits gracefully when no vera_enrich tasks are pending.
- Maigret Enricher may fail due to rapid restart loops; check `StartLimitBurst` in its unit file.
- External blocks (e.g., Cloudflare) cause fetch failures in scrapers like thatsthem-scraper; consider adjusting timing or using alternative sources.
- **Garbage names in MSV task queue**: The `msv_lookup` task queue (source groups: `msv_scraper`, `thatsthem_relative`, `msv_relative_seed`, `edina_priority`, `edina_auto`, `intel_miner`, `name_resolver`, `fl_agents`, `npi_nashville`, `auto_enrich_deepseek`, etc.) frequently accumulates invalid prompts (missing/blank names, single chars, numeric strings, placeholder words like `unknown`, `null`, `n/a`, `none`, `test`, `sample`, `placeholder`). These waste scraper cycles on Cloudflare blocks and `not_found` results. Run the cleanup SQL (see `references/msv-garbage-names-cleanup.sql`) every 4–6 hours via timer/cron. Add a validation gate at task creation in each feeder pipeline to reject bad prompts before they enter the queue.
- **MSV daily target verification**: Ensure the MSV daily target is consistent across skills and configs; as of Sep 2026, the Brian-locked target is 30,000 enriched profiles per day (not 6,000). Check the `msv-diagnostic` skill and any related configuration files for the correct target.
- **Vera enricher zombie process**: The enricher may log "🏁 Vera Enricher v2 — Finished after N cycles, 0 total enriched" yet continue running at ~100% CPU without exiting. Wastes resources for hours and blocks other processes. Detection: after seeing "Finished" in logs, check `ps -p <PID> -o pid,pcpu,etime` — if %CPU > 50% after log completion, it's stuck. Fix: `kill -TERM <PID>`, verify it exits within 30s. A replacement instance often auto-restarts with corrected parameters. Seen Sep 2026: PID 20899 stuck at 99.6% CPU for 1+ hours after logging Finish; killed with `kill -TERM 20899`; replacement PID 57668 restarted with `--max-queries 4 --sleep 300` and ran normally.
- **DeepSeek balance — RETIRED (2026-12-05)**: The DeepSeek cloud lane is removed; enrichment is not DeepSeek-funded and there is no balance to verify or hardcode. Enrichment LLM work runs on Sonic/local models. (The deepseek-standing-order skill was removed with the lane.)

## thatsthem_slow_scraper Watchdog (Tracey Biller Enrichment)

The `thatsthem_slow_scraper.py` extracts phone-only leads from Tracey Biller sources (Hawaii, hot list, nutrition networkers). Runs on Alpha at 1 req/min. Check and restart pattern:

1. Check if running: `pgrep -f thatsthem_slow_scraper`
2. If NOT running → restart:
   ```
   nohup python3 /home/successbrian/.hermes/profiles/altair/skills/prospecting/tracey-biller-enrichment/scripts/thatsthem_slow_scraper.py --immediate > /home/successbrian/thatsthem_alpha.log 2>&1 &
   ```
3. If running → log PID and uptime (`ps -p <PID> -o pid,etime,cmd`) and check recent log entries (`tail -5 /home/successbrian/thatsthem_alpha.log`).
4. Alpha and Zero have different public IPs — both run at 1 req/min simultaneously, no staggering needed.
5. Write status to `altair.second_brain` (category='system_state', tags={thatsthem,scraper,tracey,system_state,alpha,watchdog}, 7-day expiry).
6. Write dream to `altair.agent_dreams` (dream_type='cron-check').

**Pitfall:** Log timestamps may lag if the scraper hit a Cloudflare block — check both the PID uptime AND the most recent log entry time. A live PID with stale logs means the scraper is stuck mid-cycle. See `references/tracey-biller-scraper-watchdog.md` for the full runbook.

## References
- See `references/maigret-enricher-duplicate-sql-fix.md` for the exact patch applied in Sep 2026.
- See `references/msv-garbage-names-cleanup.sql` for the scheduled cleanup SQL that removes garbage names from the MSV task queue and people.people table.
- See `references/tracey-biller-scraper-watchdog.md` for the thatsthem_slow_scraper watchdog runbook (pgrep → restart → log → second_brain).