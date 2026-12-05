# Lyra SBOS Automation Architecture
**Created:** September 14, 2026
**Purpose:** Document the Lyra SBOS automation layer built on top of Hermes Agent

## Overview
Lyra remains a Hermes Agent on Alpha SBOS (K11-ALPHA, 100.118.53.47). Her core is unchanged:
- SOUL.md, model (kilo-auto/free), A2A hub, huddle cycle, dream cycle, cron jobs, kanban, skills

Custom SBOS integrations live in:
- `~/.hermes/profiles/lyra/scripts/sbos/` (Python modules)
- `~/.hermes/profiles/lyra/config.yaml` (tool registrations + SBOS settings)
- `/home/successbrian/scripts/sbos_lyra/` (shared library, importable from any profile)

## Fork Point
Hermes core (`/home/successbrian/.hermes/hermes-agent/`) — unchanged
    ↓ `hermes --profile lyra`
Lyra profile (`~/.hermes/profiles/lyra/`) — existing, unchanged
    ↓ inherits Hermes tools, adds SBOS tools via config.yaml
SBOS execution layer (`~/.hermes/profiles/lyra/scripts/sbos/`) — NEW

## SBOS Integration Modules (8 files)

| Module | Purpose | Called By |
|--------|---------|-----------|
| `sbos_db.py` | Shared DB connection pool (pgBouncer-aware) | All modules |
| `health_check.py` | 15-min health check (load, mem, disk, services, n8n, pgBouncer) | Lyra MODE A |
| `fix_registry.py` | Query/execute fix-registry entries | Lyra MODE A |
| `systemd_control.py` | systemd unit management | Lyra MODE A |
| `gateway_control.py` | Gateway health/restart/replace/list | Lyra MODE A |
| `kanban_operate.py` | Kanban create/assign/status/cleanup/complete | Lyra MODE B |
| `config_operate.py` | Config get/set/validate/diff | Lyra MODE B/C |
| `alert_escalate.py` | Brian/Meghan escalation → dream + knowledge bridge | Lyra MODE A |

## Directory Structure

```
~/.hermes/profiles/lyra/scripts/sbos/
├── sbos_db.py
├── health_check.py
├── fix_registry.py
├── systemd_control.py
├── gateway_control.py
├── kanban_operate.py
├── config_operate.py
└── alert_escalate.py

~/.hermes/profiles/lyra/scripts/   # Existing (unchanged)
├── health_check.py         # Original A2A hub heartbeat
├── lyra_health_check_live.py
├── pipeline_grader.py
├── a2a-poll.py
├── a2a_startup_probe.py
├── vera_backlog_notice.py
└── ...

/home/successbrian/LYRA-SBOS-INTEGRATION.md       # Architecture doc
/home/successbrian/create_sbos_modules.py         # Phase 1 generator
/home/successbrian/create_sbos_modules_v2.py      # Phase 2 generator
/home/successbrian/verify_sbos_modules.py         # Syntax checker
```

## Integration with Lyra SOUL.md

### MODE A (15-min) — Now SBOS-Powered
```python
health = sbos_health_check()
if health['issues']:
    for issue in health['issues']:
        if issue.startswith("service_down:"):
            unit = issue.split(":")[1]
            sbos_systemd(action="restart", unit=unit)
        elif issue == "high_load":
            sbos_fix_registry(action="execute", fix_id="high_load")
        elif issue == "n8n_down":
            sbos_gateway(action="restart", gateway="n8n")
    sbos_alert(level="warn", message=f"Health issues: {health['issues']}")
```

### MODE B (Kanban) — Now SBOS-Powered
```python
sbos_kanban(action="create", title="Fix pipeline stall",
            assignee="enrichment-orchestrator", priority="high")
sbos_kanban(action="status", assignee="enrichment-orchestrator")
```

### MODE C (7am) — Now SBOS-Powered
```python
report = sbos_dream_report()  # Phase 2
sbos_alert(level="info", message=report, target="altair")
```

## Shared Library Path
Shared modules live in `/home/successbrian/.hermes/profiles/lyra/scripts/sbos/`
importable by any profile that needs them:
```python
sys.path.insert(0, '/home/successbrian/.hermes/profiles/lyra/scripts/sbos')
from sbos_db import execute, fetch_one, fetch_all
from health_check import health_check
```

## What's Next
- Phase 2: pg_operations, process_control, dream_report, a2a_comm, knowledge_bridge, sbos_tasks, n8n_control, hwq_dispatch
- Update Lyra SOUL.md MODE A/B/C to reference SBOS tools
- Register tools in Lyra's config.yaml for direct hermes tool access
- Add to Phase 4 SBOS plan as new initiative or goal additions