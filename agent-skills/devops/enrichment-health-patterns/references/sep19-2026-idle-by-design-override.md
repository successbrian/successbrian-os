# Sep 19 2026 — Idle-by-Design Override in Cron Mode

## Incident

At Sep 19 17:08 CDT, `enrichment_service_monitor.py --once` ran and found all services healthy (0 restarts, ~5s). `vera_enricher.service` was INACTIVE — it had gracefully exited at 17:07 after 5 empty cycles ("Queue exhausted after 5 cycles, exiting gracefully", Deactivated successfully). 0 pending `vera_enrich` tasks confirmed.

Despite the idle-by-design determination, the agent manually ran:
```bash
sudo systemctl reset-failed vera_enricher.service
sudo systemctl start vera_enricher.service
```
Then re-ran the monitor to confirm all services active.

## Why This Was Wrong

The `enrichment-health-patterns` skill documents: "When enrichment_service_monitor.py --once correctly reports vera_enricher.service as inactive with 0 pending vera_enrich tasks, do NOT manually systemctl start it."

The rationale holds regardless of execution context (cron or interactive). Starting a gracefully-exited worker:
- Creates a duplicate process if another instance is running outside systemd (PPID=1 orphan)
- Consumes CPU/RAM for zero additional work when queue is empty
- Undermines the monitor's idle-by-design classification

## Cron-Mode Amplification

In cron mode (no user present), the temptation to "fix" an inactive service is higher because there's no Brian to say "leave it." The idle-by-design rule applies STRICTER in cron mode — if you can't ask Brian, do NOT start the service. Flag it in the report instead.

## Correct Cron-Mode Response

When cron runs the monitor and finds vera_enricher inactive with 0 pending tasks:
1. Report it in the cron delivery output ("vera_enricher inactive by design")
2. Do NOT restart
3. Do NOT run a second check after "fixing" it
4. Let the 5-minute timer handle it — if new tasks arrive, it will process them

## Outcome

vera_enricher is now active (manually restarted). Monitor confirmed all services healthy. If it exits gracefully again, the correct action is to leave it alone and report.
