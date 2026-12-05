# Cross-Agent Heartbeat Monitor — Sep 6 2026

## Discovery
During :30 analysis, found the **Cross-Agent Heartbeat Monitor** (`/home/dealsdesk/heartbeat_monitor.py`) running as a **standalone PID (4061)**, NOT a systemd service.

## Configuration
- **A2A Hub monitored:** Node Zero (`100.118.196.66:18087`) — NOT local hub (`127.0.0.1:18087`)
  - Reason: 19 live agents still register/heartbeat at Node Zero; local hub only has 1 agent registered
  - Migration note: Re-point to local hub ONLY AFTER full fleet migration
- **Health endpoint:** `/health` (both hubs serve status JSON here; local hub returns 404 on `/`)
- **Check interval:** 60 seconds (`CHECK_INTERVAL = 60`)
- **Stale threshold:** 300 seconds (`STALE_THRESHOLD = 300`) — matches A2A TTL
- **Alert cooldown:** 900 seconds (15 min)

## Critical Agents Monitored
| Agent ID (Hub) | Systemd Service | Alias |
|----------------|-----------------|-------|
| `vera` | `hermes-gateway-vera` | — |
| `dealsdesk` | `dealsdesk-agent` | — |
| `oliabo-lead` | `hermes-gateway-oliabo-lead` | — |
| `real-estate-intel` | `hermes-gateway-real-estate-lead` | Hub uses `real-estate-intel`, service is `real-estate-lead` |

**Removed:** `ai-scout` (zombie gateway, no SOUL, no cron, no A2A registration — kill, don't revive)

## Watched Agents (logged, no alerts)
`altair`, `lyra`, `meghan-alpha`, `mavity-zero`, `oliabo-atlanta`, `oliabo-drjerry-zoom`, `oliabo-edina`, `oliabo-followup`, `oliabo-fresno`, `oliabo-mankato`, `oliabo-mentor`, `oliabo-nashville`

## Behavior
1. Queries A2A hub via JSON-RPC `agents/list` every 60s
2. Checks `last_heartbeat` timestamp per agent — stale if >300s
3. Verifies systemd service status for critical agents
4. Alerts via Telegram → Brian + PG recovery commands + `altair.agent_dreams` logging
5. Tracks `alerted_at` timestamps to enforce 15-min cooldown

## Key Finding: Two-Layer Cron Bug Pattern
The monitor detects **Layer 1** (scheduler dead despite healthy gateway + valid keys — `last_run_at` stale since Jun 15 in dead-mlm) and distinguishes from **Layer 2** (followup job queries wrong table — `lead_scraper.email_events` vs `people.email_tracking`).

This matches the fleet-wide two-layer cron bug documented in `two-layer-cron-bug-pattern` skill.

## Process Management
- Started manually or via cron (not systemd)
- PID 4061 running since Sep 1 (uptime ~5 days)
- Memory: ~67MB RSS
- No auto-restart on failure — relies on external monitoring

## Recommendation
Consider converting to systemd service for auto-restart and standard lifecycle management:
```ini
# /etc/systemd/system/cross-agent-heartbeat-monitor.service
[Unit]
Description=Cross-Agent Heartbeat Monitor
After=network.target

[Service]
Type=simple
User=successbrian
ExecStart=/usr/bin/python3 /home/dealsdesk/heartbeat_monitor.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## Detection
```bash
# Verify running
ps -fp 4061

# Check logs (stdout/stderr not captured by journald currently)
# Would need systemd service for proper log capture
```

## Related
- `heartbeat-alert-pattern` skill — reference for heartbeat alert pattern
- `two-layer-cron-bug-pattern` skill — two-layer cron bug pattern
- `gateway-lifecycle-management` skill — gateway healthy but no output