# Watchdog.py Service Name Mismatch — Sep 19, 2026

## Incident Summary

`/home/people_enricher/monitoring/watchdog.py` produced 119 failed `sudo systemctl restart vera-worker@1` commands in ~2 hours (Sep 19 18:55–19:06 CDT), one every 60 seconds.

## Root Cause

Watchdog line 58 constructs service name as `{worker_name}-worker@{worker_id}`. For Vera, this yields `vera-worker@1` — no such systemd unit exists. The actual Vera service is `vera_enricher.service`.

## Evidence

```
# Journal entries (all failed, all from watchdog PID 5947):
Sep 19 18:55:12 ... sudo[11039]: successbrian : ... COMMAND=/usr/bin/systemctl restart vera-worker@1
Sep 19 18:55:41 ... sudo[11039]: ... COMMAND=/usr/bin/systemctl restart vera-worker@1
... (119 total)

# Verification that vera-worker@1 does not exist:
systemctl list-unit-files "vera-worker@1" → 0 unit files listed
systemctl list-units | grep vera → only hermes-gateway-vera, vera_enricher
```

## Watchdog Configuration

- Workers monitored: `["msv", "holehe", "maigret", "vera", "searxng"]` (line 161)
- Health check: heartbeat file at `/tmp/people_enricher_heartbeat_{worker_name}_{worker_id}`
- Restart threshold: 120 seconds (line 31)
- Check interval: 60 seconds (line 30)
- MSV gets IDs [1,2,3,4], all others get [1] (line 162)

## Fix Required

Watchdog.py line 58 or line 161 — either:
1. Map `worker_name="vera"` → service `vera_enricher` (no template suffix)
2. Or exclude Vera from the `-worker@N` construction

## Why Silent

The watchdog's `restart_counts` only tracks successful restarts (returncode == 0). Failed restarts don't increment the counter, so `check_restart_limits()` (threshold: 3 restarts in short period) never fires. The Telegram alert system has no `TELEGRAM_BOT_TOKEN` configured, so no alerts were sent.

## Cross-Reference

- SBOS goal#2125, task#15585 (Altair, Sep 19 19:07 CDT)
- enrichment-health-patterns skill: "Phantom Restart Loop from Service Name Mismatch" pitfall
- enrichment-service-monitor was unaffected (monitors vera_enricher.service correctly)
