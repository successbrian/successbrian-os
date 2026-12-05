# Lyra SBOS Automation Reference
**Created:** September 14, 2026
**Purpose:** Quick reference for Lyra's SBOS automation commands and services

## Lyra Profile Location
```
/home/successbrian/.hermes/profiles/lyra/
├── SOUL.md                 # Updated with SBOS tools
├── config.yaml             # Model: kilo-auto/free, 12 fallback providers
├── state/                  # Runtime state (health_status.json, automation_loop.log)
├── scripts/sbos/           # SBOS integration modules
└── scripts/*.py            # Original Lyra scripts
```

## SBOS Modules (`~/.hermes/profiles/lyra/scripts/sbos/`)

| Module | Function | Key Exports |
|--------|----------|-------------|
| `sbos_db.py` | DB pool | `execute()`, `fetch_one()`, `fetch_all()`, `transaction()` |
| `health_check.py` | 15-min check | `health_check()` → dict |
| `fix_registry.py` | Fix registry | `query_fix()`, `execute_fix()`, `log_fix_result()` |
| `systemd_control.py` | systemd | `systemd_control(action, unit)` |
| `gateway_control.py` | Gateway | `gateway_control(action, gateway)` |
| `kanban_operate.py` | Kanban | `kanban_operate(action, **kwargs)` |
| `config_operate.py` | Config | `config_operate(action, key, value, section)` |
| `alert_escalate.py` | Escalation | `alert(level, message, target)` |

## Service Commands

```bash
# Deploy all services
sudo bash /home/successbrian/deploy_lyra_sbos.sh

# Manual health check
cd /home/successbrian/.hermes/profiles/lyra/scripts/sbos
/home/successbrian/.hermes/hermes-agent/venv/bin/python lyra_15min_health.py --once

# Manual automation loop
/home/successbrian/.hermes/hermes-agent/venv/bin/python automation_loop.py

# Check service status
systemctl status hermes-lyra-gateway.service
systemctl status lyra-15min-health.timer
systemctl status lyra-automation-loop.timer

# View logs
journalctl -u lyra-15min-health.service -f
journalctl -u lyra-automation-loop.service -f

# Check health status
cat /home/successbrian/.hermes/profiles/lyra/state/lyra_health_status.json

# Check automation log
cat /home/successbrian/.hermes/profiles/lyra/state/automation_loop.log
```

## Lyra SOUL.md Commands (MODE A/B/C)

### MODE A - System Health (every 15 min)
```python
health = sbos_health_check()
if health['issues']:
    for issue in health['issues']:
        if issue.startswith("service_down:"):
            sbos_systemd(action="restart", unit=issue.split(":")[1])
        elif issue == "high_load":
            sbos_fix_registry(action="execute", fix_id="high_load")
        elif issue == "n8n_down":
            sbos_gateway_control(action="restart", gateway="n8n")
    sbos_alert(level="warn", message=f"Health issues: {health['issues']}", target="brian")
```

### MODE B - Kanban Orchestrator
```python
sbos_kanban_operate(action="create", title="Fix pipeline stall",
    assignee="enrichment-orchestrator", priority="high")
sbos_kanban_operate(action="status", assignee="enrichment-orchestrator")
```

### MODE C - Daily Deep Dive (7:00 AM)
```python
# automation_loop.py runs automatically at 7:00 AM
# Results in automation_loop.log + kanban tasks + fix proposals
```

## Systemd Services

| Service | Timer | Schedule | Type |
|---------|-------|----------|------|
| `hermes-lyra-gateway.service` | — | Always | simple |
| `lyra-15min-health.service` | `lyra-15min-health.timer` | Every 15 min | oneshot |
| `lyra-automation-loop.service` | `lyra-automation-loop.timer` | 7:00 AM daily | oneshot |

## Key Files

| File | Purpose |
|------|---------|
| `/home/successbrian/deploy_lyra_sbos.sh` | Deploy all services |
| `/home/successbrian/LYRA-SBOS-INTEGRATION.md` | Architecture doc |
| `/home/successbrian/LYRA-SBOS-IMPLEMENTATION.md` | Implementation summary |
| `~/.hermes/profiles/lyra/SOUL.md` | Lyra's updated operating modes |

## Import Pattern (for other profiles)
```python
import sys
sys.path.insert(0, '/home/successbrian/.hermes/profiles/lyra/scripts/sbos')
from sbos_db import execute, fetch_one, fetch_all
from health_check import health_check
from fix_registry import execute_fix
# etc.
```