# Enrichment Service Monitor — Session Detail (Sep 20, 2026)

## Scope
The enrichment service monitor checks and auto-restarts failed enrichment services. The script is at:
`/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py`

## Services Monitored (81 total)
- `vera_enricher.service` — main Vera enrichment worker (special handling: always restart if dead, even with 0 pending tasks)
- `enrichment-monolith.service` — 5-minute enrichment cycle coordinator
- `gemini-enrichment.service` — Gemini enrichment worker
- `msv-worker@1..10.service` — MSV enrichment workers
- `verified-msv-scraper@1..12.service` — verified MSV scrapers
- `msv-scraper@1..20.service` — MSV scrapers
- `msv-firefox@1..8.service` — MSV Firefox scrapers
- `wildcard-worker@1..12.service`, `wildcard-worker@BBB.service`, `wildcard-worker@pricing.service` — wildcard workers

## Detection Logic
1. `systemctl is-active` for each service
2. For vera_enricher only: check pending `vera_enrich` tasks in `people.tasks` (task_type `vera_enrich` only — the `'vera'` alias was removed because it caused full scans on the 10.2M-row table and 5s timeouts under load)
3. Verify actual processes via `pgrep`
4. Crash-loop detection: `systemctl show` for `ActiveState`, `ActiveEnterTimestamp`, `NRestarts`

## Restart Pattern
- If already inactive: `sudo systemctl reset-failed <service>` + `sudo systemctl start <service>` (avoids D-Bus timeout on dead services)
- If active but unhealthy: `sudo timeout 25 systemctl restart <service>` with fallback to stop+reset+start
- Wait 3s, verify active, then 2s settle
- Max 3 attempts per service before escalation

## Session Result (Sep 20 06:52 CDT)
- Timer `enrichment-service-monitor.timer` active (every 5 min, Persistent=true)
- 06:50 cron run caught `vera_enricher.service` dead (inactive/exited) and auto-restarted it in 3s
- 06:52 manual run: all 81 services healthy, 0 restarts needed
- `vera_enricher` now running cycles 0651–0652 with 0 pending tasks, 3 active processes
- Result written to `public.second_brain`

## Known Pitfalls
- D-Bus timeouts when running `systemctl start/stop/restart` as non-root — always prefix with `sudo`
- Playwright/Chromium scrapers take ~28s to start; when many are down, sequential restarts can exceed the 300s cron timeout — multi-cycle recovery is the current workaround
- `msv-firefox@5-8` were found inactive+disabled; ensure they are enabled for boot
- The monitor script was fixed to use only `vera_enrich` in the task query (the `'vera'` alias caused index misses)
