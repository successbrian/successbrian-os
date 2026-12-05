---
name: self-healing
description: Execute auto-fixes from fix-registry and log outcomes.
tags: [self-healing, auto-fix, execution, sbos]
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Self-Healing Execution Engine

## Purpose

Loads `fix-registry`, receives problem alerts, matches to fix patterns, executes the fix, logs the outcome, and reports to SBOS. Brian sees only what he needs to see.

## When to Load This Skill

When any of these arrive as alerts or messages:
- "Service X is dead / inactive / not running"
- "Job X has not run since [stale timestamp]"
- "MSV scraper returning 0 results"
- "Disk / memory pressure detected"
- "Sonic endpoint unhealthy"
- "Too many PostgreSQL connections"
- "Pipeline stalled / queue empty"
- Any production alert with a fixable pattern

## Core Loop

```
Problem arrives
    ↓
Load fix-registry
    ↓
Match problem → fix type (SILENT_FIX / BRIEF_BRIAN / ESCALATE)
    ↓
Execute fix commands
    ↓
Log outcome to ecosystem_central.self_healing_log
    ↓
Send to SBOS Telegram gateway (only if BRIEF_BRIAN or ESCALATE)
```

---

## Self-Healing Log Table

If it doesn't exist, create it:

```sql
CREATE TABLE IF NOT EXISTS ecosystem_central.self_healing_log (
    id              BIGSERIAL PRIMARY KEY,
    problem         TEXT NOT NULL,         -- what was detected
    fix_type        TEXT NOT NULL,         -- SILENT_FIX / BRIEF_BRIAN / ESCALATE
    fix_attempted   BOOLEAN DEFAULT false,
    fix_succeeded   BOOLEAN,
    fix_output      TEXT,                   -- stdout/stderr of fix attempt
    agent           TEXT DEFAULT 'altair',
    created_at      TIMESTAMPTZ DEFAULT NOW()
);
```

---

## Execution Pattern

### SILENT_FIX

```python
def execute_silent_fix(problem: str, fix_commands: list[str]) -> bool:
    """Execute fix, log to self_healing_log, never bother Brian."""
    log = {
        "problem": problem,
        "fix_type": "SILENT_FIX",
        "fix_attempted": True,
        "fix_succeeded": False,
        "fix_output": "",
        "agent": "altair"
    }
    
    for cmd in fix_commands:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        log["fix_output"] += f"\n$ {cmd}\n{result.stdout}\n{result.stderr}"
        if result.returncode != 0:
            log["fix_succeeded"] = False
            break
    else:
        log["fix_succeeded"] = True
    
    insert_log(log)
    return log["fix_succeeded"]
```

### BRIEF_BRIAN

```python
def execute_brief_fix(problem: str, fix_commands: list[str], 
                     confirmation_msg: str) -> bool:
    """Execute fix, log, send one-line confirmation to Brian."""
    success = execute_silent_fix(problem, fix_commands)
    
    if success:
        send_to_sbos_gateway(confirmation_msg, priority=2, agent="altair")
    else:
        escalate(problem, f"Auto-fix failed for: {problem}")
    
    return success
```

### ESCALATE

```python
def escalate(problem: str, message: str, priority: int = 1):
    """Send to SBOS gateway as escalation."""
    send_to_sbos_gateway(
        f"[ESCALATE] {problem}\n\n{message}",
        priority=priority,
        agent="altair"
    )
    log = {
        "problem": problem,
        "fix_type": "ESCALATE",
        "fix_attempted": False,
        "fix_succeeded": False,
        "fix_output": message,
        "agent": "altair"
    }
    insert_log(log)
```

---

## Send to SBOS Gateway

```python
import redis, json
from datetime import datetime

def send_to_sbos_gateway(text: str, priority: int = 2, agent: str = "altair"):
    """Push to Redis outbox for SBOS gateway to pick up."""
    r = redis.Redis(host="127.0.0.1", port=6379,
                     password="RedisA2A2026SecurePass", decode_responses=True)
    
    payload = {
        "from": agent,
        "text": text,
        "priority": priority,
        "urls": [],
        "_retry": 0,
        "_ts": datetime.utcnow().isoformat()
    }
    
    r.lpush("successbrian:outbox", json.dumps(payload))
```

---

## Log to Database

```python
import psycopg2

def insert_log(log: dict):
    conn = psycopg2.connect(
        host="127.0.0.1", port=5432,
        dbname="ecosystem_central", user="postgres"
    )
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO self_healing_log
                (problem, fix_type, fix_attempted, fix_succeeded, fix_output, agent)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            log["problem"], log["fix_type"], log["fix_attempted"],
            log["fix_succeeded"], log["fix_output"][-2000:], log.get("agent", "altair")
        ))
        conn.commit()
    conn.close()
```

---

## Common Fix Sequences

### Restart Systemd Service

```python
def fix_service_restart(service_name: str, script_path: str) -> list[str]:
    """Restart a dead systemd service if its script exists."""
    return [
        f"systemctl show {service_name} -p ExecStart --value",
        f"systemctl restart {service_name}",
        f"sleep 3",
        f"systemctl is-active {service_name}",
    ]
```

### Fix Cron Staleness

```python
def fix_cron_stale(job_name: str) -> dict:
    """Diagnose why a cron job is stale."""
    sched_result = subprocess.run(
        "systemctl is-active cron.service", shell=True, capture_output=True, text=True
    )
    if sched_result.stdout.strip() != "active":
        return {
            "commands": ["systemctl restart cron"],
            "type": "SILENT_FIX",
            "confirmation": "Cron scheduler was dead, restarted"
        }
    return {
        "commands": [],
        "type": "SILENT",  # no fix needed
        "confirmation": None
    }
```

### Fix Duplicate Message Flood

```python
def fix_duplicate_flood() -> dict:
    """Run dedup cleanup and re-populate Redis seen set."""
    return {
        "commands": [
            "/usr/bin/python3 /home/successbrian/scripts/meghan_intel_bridge.py",
        ],
        "type": "SILENT_FIX",
        "confirmation": None
    }
```

---

## Anti-Patterns

**Never do these:**
- Restart a service whose ExecStart script is missing (enters restart loop, wastes CPU)
- Escalate without first attempting the fix
- Send Brian a problem description — send only the fix confirmation or the escalation
- Escalate the same problem more than 3 times without marking it "auto-fix failing, needs review"
- Auto-fix anything involving money movement without BRIEF_BRIAN minimum

## Related Skills

- `fix-registry` — problem → fix mapping with command sequences
- `production-alert-remediation` — detailed diagnostic steps and false-positive detection
- `lyra-auto-healing` — Lyra's 19-category classification and restart patterns
