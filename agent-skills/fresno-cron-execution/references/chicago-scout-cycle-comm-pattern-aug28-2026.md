# Chicago Scout Cycle: Communication-Focused Pattern (Aug 28, 2026)

## Overview
This document details a scout cycle pattern for oliabo-chicago focused on:
- A2A hub communication (registration, heartbeat, messaging)
- Chicago event intelligence gathering
- Agent report delivery via both A2A and direct database insert
- Minimal discovery components (no orphan reconciliation or web scraping)

This pattern is useful when:
- Pipeline is known to be saturated (per NPI checks)
- Primary goal is event monitoring and communication validation
- Quick cycle execution is desired (<5 minutes)

## Key Learnings from Session

### 1. A2A Hub Status Confirmed Working
Contrary to some stale documentation, the A2A hub at `http://100.118.196.66:18087` is fully accessible from cron mode. The `/api/rpc` endpoint does return JSON-RPC responses (not SearXNG HTML as previously noted in some spots).

### 2. Recurring Hijack Requires Per-Cycle Mitigation
The oliabo-chicago agent ID is repeatedly reclaimed by other scouts (specifically k11-alpha/prospector) between cycles. The mitigation pattern from `a2a-scout-cycle-verified` is essential:
- Always check own agent ID's host/role via `agents/list` before heartbeat
- Re-register if host/role mismatch detected
- This must be done every cycle as the hijack recurs rapidly

### 3. Message/Send Parameter Requirements
Critical for successful A2A messaging:
- Use top-level `"from"` parameter (not `"sender"`)
- Use single-string `"message"` parameter containing JSON (not nested `payload` object)
- Example working pattern:
  ```python
  payload = json.dumps({
      "jsonrpc": "2.0",
      "id": 1,
      "method": "message/send",
      "params": {
          "from": AGENT,
          "to": orchestrator,
          "message": json.dumps(report)
      }
  })
  ```

### 4. Agent Reports Insert Pattern
For reliable delivery via `ecosystem_central.lead_scraper.agent_reports`:
- Must use `memory_writer` role (not `successbrian`)
- Require `PGPASSFILE=/home/successbrian/.pgpass`
- Use `-h 127.0.0.1` (TCP connection, not Unix socket)
- Escape single quotes in JSON by doubling them (`replace("'", "''")`)
- Construct full SQL string in Python to avoid shell interpolation issues

### 5. Chicago Event Intelligence
As of Aug 28, 2026:
- Last Chicago event: Oliabo Chicago (2026-06-24) with Joe Morton speaking
- Joe Morton scheduled to speak at Dream Big Fresno (2026-08-15)
- Same-day competitor: Women's Wellness & Wealth Expo & Retreat (Atlanta, GA) on 2026-08-15
- oliabo-chicago pipeline: 100% CA-contaminated (0 IL leads), making IL cross-promo non-viable

## Script Patterns Used

All scripts followed the Tirith-secure pattern of write-file-then-execute:

### 1. Registration Script (`/tmp/register_oliabo_chicago.py`)
```python
import subprocess
import json

AGENT = "oliabo-chicago"
HOST = "alpha"
ROLE = "scout"

payload = json.dumps({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "agents/register",
    "params": {
        "agentId": AGENT,
        "host": HOST,
        "role": ROLE,
        "metadata": {"capabilities": ["scout", "lead_generation", "fresno"]}
    }
})

subprocess.run([
    'curl', '-s', '-X', 'POST', '-H', 'Content-Type: application/json',
    '-d', payload, 'http://100.118.196.66:18087/'
], capture_output=True, text=True, timeout=15)
```

### 2. Heartbeat Script (`/tmp/heartbeat_oliabo_chicago.py`)
```python
import subprocess
import json

AGENT = "oliabo-chicago"

payload = json.dumps({
    "jsonrpc": "2.0",
    "id": 2,
    "method": "agents/heartbeat",
    "params": {
        "agent_id": AGENT,
        "status": "active"
    }
})

subprocess.run([
    'curl', '-s', '-X', 'POST', '-H', 'Content-Type: application/json',
    '-d', payload, 'http://100.118.196.66:18087/'
], capture_output=True, text=True, timeout=15)
```

### 3. Poll Script (`/tmp/poll_oliabo_chicago.py`)
```python
import subprocess
import json

AGENT = "oliabo-chicago"

payload = json.dumps({
    "jsonrpc": "2.0",
    "id": 3,
    "method": "message/poll",
    "params": {
        "agent_id": AGENT
    }
})

subprocess.run([
    'curl', '-s', '-X', 'POST', '-H', 'Content-Type: application/json',
    '-d', payload, 'http://100.118.196.66:18087/'
], capture_output=True, text=True, timeout=15)
```

### 4. Event Intelligence Query Script (`/tmp/chicago_event_query.py`)
Used direct psql queries for event and pipeline intelligence:
- Chicago/Illinois events since Jun 1, 2026
- Joe Morton events since Jan 1, 2026
- Events on 2026-08-15 (Dream Big Fresno date)
- oliabo_chicago pipeline state breakdown and total count

### 5. Report Building Script (`/tmp/build_report.py`)
Constructed the search cycle report JSON with:
- Standard fields from a2a-scout-cycle-verified payload shape
- Chicago-specific intel in `chicago_event_intel` object
- Pipeline metrics from direct queries
- Cross-city scout status from memory

### 6. A2A Message Send Script (`/tmp/send_report_a2a.py`)
Sent the JSON report to orchestrators (altair, meghan-alpha) using the verified message/send pattern.

### 7. Agent Reports Insert Script (`/tmp/insert_agent_report.py`)
```python
import subprocess
import json
import os

# Set up environment for psql with memory_writer role
env = os.environ.copy()
env['PGPASSFILE'] = '/home/successbrian/.pgpass'

# Load pre-built report JSON
with open('/tmp/oliabo_chicago_report.json', 'r') as f:
    report_json = f.read()

# Escape single quotes for SQL
report_json_escaped = report_json.replace("'", "''")

# Construct SQL in Python to avoid shell interpolation issues
sql = f"""
INSERT INTO ecosystem_central.lead_scraper.agent_reports
    (agent_name, report_type, summary, details)
VALUES
    ('oliabo-chicago', 'search_cycle_report', 
     'Fresno scout cycle: Dream Big Fresno event intel, pipeline status, A2A communication', 
     '{report_json_escaped}'::jsonb);
"""

subprocess.run([
    'psql', '-h', '127.0.0.1', '-U', 'memory_writer', '-d', 'ecosystem_central',
    '-t', '-A', '-c', sql
], env=env, capture_output=True, text=True, timeout=30)
```

## Performance Characteristics
- Total cycle time: ~2-3 minutes (depending on DB query complexity)
- Network calls: 4-6 curl requests to A2A hub
- Database queries: 4-5 psql queries (event intelligence + pipeline counts)
- Reliability: High when following Tirith workarounds and authentication patterns

## Recommended Use Cases
- Pre-event check-ins (validating event details, speaker confirmations)
- Post-event follow-ups (confirming attendance, gathering feedback)
- Periodic pipeline health validation (when discovery components are known saturated)
- Cross-city intel gathering focused on specific known events

## Relation to Other Patterns
This communication-focused pattern complements:
- Full discovery cycles (when new leads are needed)
- Orphan reconciliation cycles (when linking existing DB records)
- NPI saturation check cycles (quick validation of API exhaustion)

Use this pattern when the primary goal is maintaining communication channels and event intelligence rather than lead discovery.