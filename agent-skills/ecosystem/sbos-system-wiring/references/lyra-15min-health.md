# Lyra 15-Min Health Check Service Design
**Created:** September 14, 2026
**Purpose:** Document the 15-minute health check daemon with auto-fix

## Overview
The 15-min health check (`lyra_15min_health.py`) runs as a systemd service triggered by a timer every 15 minutes. It performs a structured health check and executes auto-fixes for detected issues.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    15-MIN HEALTH CHECK                        │
│  Triggered: lyra-15min-health.timer (every 15 min)          │
│  Runs: lyra-15min-health.service (oneshot)                  │
└─────────────────────────────────────────────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ▼               ▼               ▼
    ┌─────────────────┐ ┌─────────────┐ ┌──────────────┐
    │  HEALTH CHECK   │ │  AUTO-FIX   │ │  LOG +       │
    │  (health_check) │ │  (per issue)│ │  ESCALATE    │
    │  Returns JSON:  │ │  • restart  │ │  • Log to    │
    │  {health,       │ │    service  │ │    journal   │
    │   checks,       │ │  • fix      │ │  • Escalate  │
    │   issues}       │ │    registry │ │    critical  │
    └─────────────────┘ └─────────────┘ └──────────────┘
```

## Health Check Metrics

| Metric | Source | Threshold | Issue If |
|--------|--------|-----------|----------|
| load_1min | /proc/loadavg | > 20 | high_load |
| mem_used_gb | free -g | — | (informational) |
| disk_pct | df -h / | > 90 | disk_full |
| service:svc | systemctl is-active | != active | service_down:svc |
| n8n | curl /healthz | != 200 | n8n_down |
| pgbouncer_pools | pgbouncer SHOW POOLS | < 1 | (informational) |
| recent_agent_activity | agent_dreams | == 0 | (informational) |

### Services Monitored
- `sbos-autonomous-monitor`
- `sbos-autonomous-executor`
- `pg-outbox-bridge`
- `n8n`
- `pgbouncer`

## Auto-Fix Actions

| Issue | Action | Escalation |
|-------|--------|------------|
| `service_down:{svc}` | `systemd_control("restart", svc)` | warn if restart fails |
| `high_load` | `execute_fix("auto_high_load_v2")` | info on execution |
| `n8n_down` | `systemd_control("restart", "n8n")` | critical if restart fails |
| `disk_full` | (no auto-fix yet) | warn |

## Status Output

Writes current status to:
```
/home/successbrian/.hermes/profiles/lyra/state/lyra_health_status.json
```

Format:
```json
{
  "timestamp": 1694712000.123,
  "checks": {
    "load_1min": 27.5,
    "mem_used_gb": 21,
    "disk_pct": 82,
    "services": {
      "sbos-autonomous-monitor": "active",
      "sbos-autonomous-executor": "active",
      "pg-outbox-bridge": "active",
      "n8n": "active",
      "pgbouncer": "active"
    },
    "n8n": "healthy",
    "pgbouncer_pools": 5,
    "recent_agent_activity": 12
  },
  "issues": ["high_load", "service_down:holehe-turbo"],
  "health": "degraded"
}
```

## Logging

All runs logged to systemd journal (StandardOutput=journal, StandardError=journal).

Example log entries:
```
2026-09-14 07:00:00 | HEALTH: degraded | load=27.5 | mem=21GB | disk=82% | n8n=healthy
2026-09-14 07:00:00 | AUTO-FIX: service_down:holehe-turbo -> restarting
2026-09-14 07:00:01 | AUTO-FIX: holehe-turbo restarted successfully
2026-09-14 07:00:01 | AUTO-FIX: high_load -> executing mitigation
2026-09-14 07:00:01 | AUTO-FIX: high_load -> success
```

## Modes

### Daemon Mode (default)
```bash
python lyra_15min_health.py
# Runs health check every 15 minutes (sleep 900)
```

### Single Run Mode (for cron/manual)
```bash
python lyra_15min_health.py --once
# Runs once, prints JSON to stdout, exits
```

## Systemd Integration

### Service: `lyra-15min-health.service`
```ini
[Unit]
Description=Lyra 15-min SBOS Health Check Daemon
After=network.target postgresql.service
Wants=postgresql.service

[Service]
Type=simple
User=successbrian
WorkingDirectory=/home/successbrian/.hermes/profiles/lyra/scripts/sbos
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python lyra_15min_health.py
Restart=on-failure
RestartSec=30
StandardOutput=journal
StandardError=journal
Environment=PGPASSWORD=Succe55Brian!2026
Environment=SBOS_PG_HOST=100.118.53.47
Environment=SBOS_PG_PORT=6432
Environment=PGUSER=successbrian

[Install]
WantedBy=multi-user.target
```

### Timer: `lyra-15min-health.timer`
```ini
[Unit]
Description=Run Lyra 15-min health check every 15 minutes
Requires=lyra-15min-health.service

[Timer]
OnCalendar=*:0/15
Persistent=true

[Install]
WantedBy=timers.target
```

## Deployment

```bash
sudo bash /home/successbrian/deploy_lyra_sbos.sh
```

## Extensibility

To add new health checks:
1. Add metric collection to `health_check()` in `health_check.py`
2. Add threshold check and issue name
3. Add auto-fix case in `run_health_check()` in `lyra_15min_health.py`
4. Add fix to fix_registry if recurring
5. Deploy updated service

## Integration with Automation Loop

The daily automation loop (`automation_loop.py`) reads the 24h pattern of issues from health check logs to:
- Propose new auto-fixes for recurring issues
- Create kanban tasks for patterns needing human attention
- Recommend threshold adjustments
- This creates a feedback loop: more automation → fewer issues → better patterns → more automation