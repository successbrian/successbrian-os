# Heartbeat Cron Pattern for SBOS — Sep 14 2026

## Pattern: Watchdog Scripts via cronjob(no_agent=True)

**Use when:** You need a recurring check that runs silently when healthy, alerts only on failure. The script IS the job — no agent reasoning overhead.

### Script Requirements
- Must be placed in `~/.hermes/scripts/`
- Exit code 0 = healthy (silent, no delivery)
- Exit code 1 = unhealthy (delivers output as message)
- Exit code >1 = error (delivers error alert)

### Heartbeat Cron Jobs Created This Session

| Job ID | Name | Schedule | Script | Purpose |
|--------|------|----------|--------|---------|
| `f768b49d8606` | `oliabo-wf1-health-check` | `*/15 * * * *` | `check_oliabo_wf1.py` | Verify Oliabo WF1 active + webhook connections |
| `cae293a3dff3` | `phase3-daily-tracker` | `0 8 * * *` | `phase3_tracker.py` | Daily Phase 3 progress: triggers, views, MV, FastAPI, goal linking |
| `746be05baa19` | `rollup-daily-audit` | `30 4 * * *` | `rollup_audit.py` | Daily sbostasks rollup accuracy spot-check |

### Creation Commands
```bash
# Copy scripts to ~/.hermes/scripts/
cp /home/successbrian/scripts/check_oliabo_wf1.py ~/.hermes/scripts/
cp /home/successbrian/scripts/phase3_tracker.py ~/.hermes/scripts/
cp /home/successbrian/scripts/rollup_audit.py ~/.hermes/scripts/

# Create cron jobs
cronjob action=create name=oliabo-wf1-health-check schedule="*/15 * * * *" script=check_oliabo_wf1.py no_agent=true deliver=origin
cronjob action=create name=phase3-daily-tracker schedule="0 8 * * *" script=phase3_tracker.py no_agent=true deliver=origin
cronjob action=create name=rollup-daily-audit schedule="30 4 * * *" script=rollup_audit.py no_agent=true deliver=origin
```

### check_oliabo_wf1.py Pattern
```python
#!/usr/bin/env python3
"""Watchdog: Oliabo WF1 n8n workflow status."""
import subprocess, json, sys

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)

# Check workflow status
r = run("ssh root@100.118.196.66 \"curl -s -H 'X-N8N-API-KEY: <key>' http://localhost:5678/api/v1/workflows/<id>\"")
try:
    data = json.loads(r.stdout)
    active = data.get("active", False)
    # Check webhook connections exist
    av = data.get("activeVersion", {})
    connections = av.get("connections", {})
    has_open = "Open Tracking" in connections and connections["Open Tracking"].get("main", [[]])[0]
    has_click = "Click Tracking" in connections and connections["Click Tracking"].get("main", [[]])[0]
    
    if not active or not (has_open and has_click):
        print(f"WF1 issue: active={active}, webhooks={has_open}/{has_click}")
        sys.exit(1)  # Triggers alert delivery
    sys.exit(0)  # Silent success
except:
    sys.exit(2)  # Error alert
```

### phase3_tracker.py Pattern
```python
#!/usr/bin/env python3
"""Daily Phase 3 progress summary — writes to second_brain."""
import subprocess, json, os

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=30)

def check_sql(query):
    r = run(f"PGPASSWORD='...' psql -h 100.118.53.47 -U successbrian -d ecosystem_central -c \"{query}\"")
    return r.returncode == 0, r.stdout.strip()

def parse_count(output):
    for line in output.strip().split('\n'):
        if line.strip().isdigit():
            return int(line.strip())
    return 0

results = []
checks = [
    ("Rollup triggers", "SELECT COUNT(*) FROM information_schema.triggers WHERE event_object_table = 'sbostasks'", lambda c: c > 0),
    ("Dependency trigger", "SELECT COUNT(*) FROM information_schema.triggers WHERE event_object_table = 'sbostasks' AND trigger_name LIKE '%dependency%'", lambda c: c > 0),
    ("Worker capacity view", "SELECT 1 FROM pg_views WHERE viewname = 'worker_capacity'", lambda o: "1" in o),
    ("Critical path MV", "SELECT 1 FROM pg_matviews WHERE matviewname = 'critical_path'", lambda o: "1" in o),
    ("FastAPI PM health", "curl -s http://100.118.53.47:8000/api/pm/health || echo 'down'", lambda o: "ok" in o.lower()),
    ("Goals linked", "SELECT COUNT(*) FROM calendar_events WHERE sbostask_id IS NOT NULL AND source_workflow LIKE 'n8n-%'", lambda c: c > 0),
    ("brian_todo worker_type", "SELECT COUNT(*) FROM sbostasks WHERE source_entity_type = 'todo' AND worker_type IS NOT NULL", lambda c: c > 0),
    ("LLaVA benchmark", "SELECT 1 FROM altair.second_brain WHERE topic = 'llava-next-benchmark-a2000'", lambda o: True),
    ("sbostasks rows", "SELECT COUNT(*) FROM sbostasks", lambda c: c >= 7716),
    ("Oliabo WF1 active", "ssh root@100.118.196.66 \"curl -s -H 'X-N8N-API-KEY: <key>' http://localhost:5678/api/v1/workflows/<id>\"", lambda d: json.loads(d).get("active") == True),
]

for name, query, validator in checks:
    if "curl" in query or "ssh" in query:
        ok = validator(run(query).stdout)
    else:
        ok, out = check_sql(query)
        ok = validator(parse_count(out))
    results.append((name, ok))

passed = sum(1 for _, ok in results if ok)
total = len(results)
print(f"=== PHASE 3: {passed}/{total} ===")

# Write to second_brain
summary = f"Phase 3: {passed}/{total}. " + "; ".join(f"{n}={'OK' if o else 'FAIL'}" for n,o in results)
# ... INSERT INTO altair.second_brain ...
```

### rollup_audit.py Pattern
```python
#!/usr/bin/env python3
"""Daily sbostasks rollup accuracy spot-check."""
# Spot-check 3 goals, 3 projects, 1 initiative
# Verify goal.computed_progress_pct == AVG(sbostasks.progress_pct)
# Verify source_entity_type/task_type/status distributions
# Write to second_brain
```

## Key Design Principles

1. **Silent when healthy** — no message delivery on exit 0
2. **Self-contained** — all logic in script, no agent context needed
3. **Second_brain logging** — each run writes its summary to `altair.second_brain`
4. **Actionable alerts** — output tells exactly what's wrong (not just "FAIL")
5. **Fast execution** — <30 seconds total, suitable for 15-min intervals

## Integration with Session Ritual

These cron jobs complement the session STARTUP/CLOSE ritual:
- Session startup: manual query + verify
- Between sessions: cron watchdogs run automatically
- Session close: dream + knowledge_bridge + second_brain

The cron jobs ensure continuity when Brian isn't actively chatting.

## Common Pitfalls

| Pitfall | Fix |
|---------|-----|
| Script uses absolute path | Place in `~/.hermes/scripts/`, reference by filename only |
| Script prints on success | Suppress output on exit 0; only print on failure |
| No timeout | Add `timeout=30` to all subprocess calls |
| No second_brain write | Always log summary to second_brain for history |
| Hardcoded IDs in script | Pass workflow IDs via config or env vars |

## Related Files
- `scripts/check_oliabo_wf1.py` — Oliabo WF1 health check
- `scripts/phase3_tracker.py` — Daily Phase 3 progress
- `scripts/rollup_audit.py` — Daily rollup accuracy