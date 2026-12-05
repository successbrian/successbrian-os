# Configuration Drift: Standalone Process with Different CLI Flags (Sep 17, 2026)

## What Happened

`vera_enricher.service` was `inactive (dead)` per systemd (exhausted queue, deactivated at 04:13:09 CDT). But a process was still running:

```
PID 47682  PPID=1  /home/successbrian/.hermes/hermes-agent/venv/bin/python -u /home/people_enricher/scrapers/vera/vera_enricher.py --seed-limit 50 --batch 5 --max-queries 4 --sleep 300
```

The systemd unit's ExecStart uses DIFFERENT flags:
```
--seed-limit 50 --batch 5 --max-queries 10 --sleep 60
```

## Why It Matters

- Two instances of the same logical service running with different parameters — resource competition without visibility
- The standalone process has PPID=1 (orphan), surviving systemd lifecycle
- If a new vera_enrich task arrives, systemd won't restart the service (queue says empty), but the standalone process may or may not pick it up depending on its own idle logic
- Monitoring only checks `systemctl is-active` — the standalone instance is invisible to the service monitor

## Detection Pattern

After confirming a service is inactive with 0 pending tasks (idle-by-design), check for configuration drift:

```bash
# 1. Find any running instance
ps aux | grep <script_name> | grep -v grep

# 2. Get systemd ExecStart flags
systemctl cat <service> 2>/dev/null | grep ExecStart

# 3. Compare — if flags differ, configuration drift exists
#    Example: --sleep 300 (standalone) vs --sleep 60 (systemd)
#             --max-queries 4 (standalone) vs --max-queries 10 (systemd)
```

## Resolution

1. Stop the standalone process: `sudo kill <PID>`
2. Verify no remaining processes: `pgrep -f <script_name>`
3. Optionally reset-failed the service: `sudo systemctl reset-failed <service>`
4. Let systemd manage the service going forward

## Related

- `enrichment-service-monitor` skill has a similar config-drift detection step (requires `hermes curator adopt enrichment-service-monitor` to update)
- `enrichment-health-patterns` skill covers PGREP orphan check and idle-by-design pitfalls
