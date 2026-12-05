# Node Zero (srv1485029) — Read-Only Service/Process/Log Audit
## Date: 2026-09-13
## Auditor: Hermes Agent (openrouter/free / kilocode)

## Audit Workflow (read-only, no modifications)

### Systemd Service Inventory
- `systemctl list-units --all | grep -E "(msv|youtube|vera|social)"` — lists all relevant units
- `systemctl status <service>` — active/inactive/dead/not-found status
- `systemctl is-active <service>` — concise active check
- `systemctl list-units --failed` — shows all failed units

### Journal Logs
- `journalctl -u <service> -n 50 --no-pager` — last 50 lines of service journal
- `journalctl -u <service> --since "2026-09-13 09:00" --no-pager` — timed window
- Key patterns: exit codes (0=SUCCESS, 1=FAILURE), restart counters, "no pending tasks", "queue exhausted"

### Process Inventory
- `ps aux | grep -E "(msv|youtube|vera|social|thatsthem|enricher|scraper|worker|daemon)" | grep -v grep` — running processes
- Identify PID, CPU %, MEM %, command line for each

### System Resources
- `free -m` — memory usage (total/used/free/shared/buff/cache)
- `df -h /` — disk usage on root
- `uptime` — load average

### Timer Inventory
- `systemctl list-timers --all` — all active timers with NEXT/LEFT/LAS columns
- Identify timers that should be firing but aren't, or timers firing with no active service

### Service Status Matrix
Create a table like:
| Service | Status | Since | Notes |
|---------|--------|---------|-------|
| msv-enrich-tracker | INACTIVE (dead) | 10:30 CDT | Timer active but service dead; last run completed successfully |
| msv-worker@1 | activating auto-restart (FAILURE) | 10:43 CDT | exit code 1, restart counter at 14+ |
| youtube-pipeline | DOES NOT EXIST | — | Context mentions active/failed but no unit file |
| people-social-finder | NOT-FOUND | — | Unit file entirely missing |

### Evidence Collection
- Capture exact `systemctl status` output for each relevant service
- Capture `journalctl -u <service>` output showing last run cycle
- Record `ps aux` process listings with resource usage
- Note any `systemctl list-units --failed` entries
- Document timer status vs service status mismatches

## Key Findings: Node Zero (srv1485029)

### msv_worker.py Syntax Error — Crash Loop Root Cause
- **File**: `/home/people_enricher/workers/msv_worker.py` line 23
- **Bug**: Unterminated string literal in SQL query string spanning two Python lines with `\n` inside
- **Error when running manually**: `SyntaxError: unterminated string literal (detected at line 23)`
- **Symptom**: All 3 `msv-worker@1,2,3` services loop in auto-restart with exit code 1/FAILURE
- **Restart counter**: At 14+ attempts on msv-worker@1, each restart fails immediately
- **Fix**: Rewrite the SQL query to use proper Python string handling (triple-quotes or merged line)

```python
# Before (broken):
r = subprocess.run(
    ["psql -h 127.0.0.1 -p 6432 -U successbrian -d ecosystem_central\n     -t -A -c", query],
    capture_output=True, text=True, timeout=timeout
)

# After (fixed):
r = subprocess.run(
    ["psql -h 127.0.0.1 -p 6432 -U successbrian -d ecosystem_central", "-t", "-A", "-c", query],
    capture_output=True, text=True, timeout=timeout
)
```

### Service Status Observations

| Service | Status | Key Evidence |
|---------|--------|-------------|
| `msv-enrich-tracker.service` | INACTIVE (dead) | Timer fires at 5min intervals; last run 10:30 completed: pending=1850507 completed_today=3482 failed_today=0 cf_blocks_today=909/910 (100%) |
| `msv-task-queue-feeder.service` | INACTIVE (dead) | Completed 1842977 clean pending tasks; disabled preset — healthy exit |
| `msv-task-queue-maintenance.service` | INACTIVE (dead) | Disabled preset entirely — no maintenance pipeline running |
| `msv-task-queue-collector.service` | INACTIVE (dead) | Completed 100 tasks/0 failed; disabled preset — healthy exit |
| `msv-throughput-check.service` | INACTIVE (dead) | Completed successfully; timer exists but service inactive |
| `msv-worker@1,2,3` | activating auto-restart (FAILURE) | exit code 1, restart counters at 14+; caused by msv_worker.py syntax error |
| `vera_enricher.service` | INACTIVE (dead) | Exited gracefully after 15 cycles, 17 total enriched, empty queue |
| `people-social-finder.service` | NOT-FOUND | Unit file entirely missing from `/etc/systemd/system/` |
| `hermes-gateway-vera.service` | ACTIVE (running) | 1 day 7h ago; PID 57316; 20 tasks; 328.5M memory |
| `maigret-enricher.service` | ACTIVE (running) | Cycling, no pending tasks (sleeping 30s); PID 19830 |
| `msv-firefox@1-19` | ACTIVE (running) | 19 Firefox scraper instances |
| `msv-scraper@1-20` / `verified-msv-scraper@1-8` | ACTIVE (running) | 28 total MSV scraper instances |
| `youtube_daemon.py` | RUNNING (no systemd) | PID 48245 since Sep 11 10:21; no systemd unit management |
| `thatsthem-scraper@1,2` + `thatsthem-slow-scraper` | ACTIVE (running) | 3 ThatsThem scraper instances |

### PostgreSQL Resource State
- Memory: 28.8GB used of 92GB (31% utilization, 8GB free + 80GB buffer cache)
- Swap: 8.6GB used of 207GB (4% utilization)
- Load average: 18.12, 17.76, 17.82 — high but expected on 92GB RAM
- Many `memory_writer` and `parallel_worker` processes active

### Automation Opportunities
1. **Fix `msv_worker.py` syntax error** — resolves all 3 msv-worker crash loops
2. **Create `youtube-pipeline.service` systemd unit** — `youtube_daemon.py` runs unmanaged
3. **Create `people-social-finder.service`** or remove reference — unit file missing
4. **Investigate `msv-enrich-tracker` timer-service mismatch** — timer active but service stays inactive
5. **Review `msv-task-queue-maintenance` disabled state** — determine if re-enablement is warranted
6. **Set up YouTube pipeline systemd + timer** for proper service management

## Recommendations (Read-Only)

1. **Prioritize `msv_worker.py` fix** — this single syntax error prevents 3 MSV workers from running; patch the file and restart services
2. **Create missing systemd units** — `youtube-pipeline.service` and `people-social-finder.service` for proper service lifecycle management
3. **Audit timer-service alignment** — `msv-enrich-tracker.timer` fires but `msv-enrich-tracker.service` stays inactive; verify dependency configuration
4. **Monitor PostgreSQL connection pressure** — 28.8GB used with many parallel workers; ensure connection limits are adequate
5. **Document service status baselines** — create a regular audit cycle using the workflow above to catch degradations early