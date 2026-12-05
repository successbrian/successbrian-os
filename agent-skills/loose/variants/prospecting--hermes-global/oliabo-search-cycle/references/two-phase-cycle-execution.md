# Two-Phase Cycle Execution — Hub Ops Separated from Pipeline Audit

**Observed:** Jul 13, 2026 — The canonical `oliabo-atlanta-cycle.py` script
timed out at 120s on the pipeline audit phase for a 420K-entry pipeline.

## The Problem

The canonical `scripts/atlanta/oliabo-atlanta-cycle.py` script runs hub
operations (register, heartbeat, poll, ack) AND pipeline audit (5 SQL tier
queries + email/scraper/events queries) in a **single `terminal()` call**.
When the pipeline exceeds ~400K records, the 5 individual tier queries take
25-60s each, plus email (45s) and scraper queries, totaling **150-240s** —
exceeding the 120s `terminal()` timeout.

**Symptom:** Script output shows hub ops completed (hb, poll, ack) but the
pipeline audit is cut off. No score distribution, no event list, and report
may not be sent.

## The Fix: Two-Phase Execution

Split the cycle into two `terminal()` calls:

### Phase 1: Hub Ops (quick — ~10s)
```python
# Triggers: register/heartbeat/poll/ack + hub telemetry
# Time budget: 30s
terminal("python3 scripts/atlanta/oliabo-atlanta-cycle.py", timeout=50)
```

This handles: rpc.discover, hub/status, registration check, heartbeat, poll,
ack, inbox write. It will time out on pipeline audit but the hub interactions
all complete first (they're near-instant).

### Phase 2: Pipeline Audit + Report Send (slow — ~180s)
```python
# Triggers: fast queries per tier + email/scraper/events + message/send
# Time budget: 180s
terminal("python3 /tmp/post-cycle-audit.py", timeout=200)
```

This script:
1. Polls hub again (may find messages that accumulated since Phase 1)
2. Runs individual fast SQL queries (60s timeout each — runs in background)
3. Builds report payload
4. Sends to orchestrators via `message/send`

### Post-Cycle Audit Script Template

```python
#!/usr/bin/env python3
"""Post-cycle: fast pipeline audit + A2A report send.
Run after the main cycle script. Assumes agent is already registered+heartbeating."""
import json, time, os, subprocess
from urllib.request import Request, urlopen
from datetime import datetime, timezone

HUB = "http://100.118.196.66:18087"
AGENT = "oliabo-atlanta"
ORCHESTRATORS = ["meghan-alpha", "altair"]
PGPASS = "/home/successbrian/.pgpass"
CYCLE_TS = time.time()

def rpc(method, params=None):
    body = json.dumps({"jsonrpc":"2.0","method":method,
                       "params":params or {},"id":1}).encode()
    req = Request(HUB, data=body, headers={"Content-Type":"application/json"})
    try:
        with urlopen(req, timeout=15) as resp: return json.loads(resp.read())
    except Exception as e:
        return {"error":str(e), "result":{}}

def pg_query(dbname, sql, timeout=30):
    env = os.environ.copy(); env["PGPASSFILE"] = PGPASS
    try:
        r = subprocess.run(
            ["psql","-h","127.0.0.1","-p","5432","-U","memory_writer",
             "-d",dbname,"-tA","-F|","-c",sql],
            env=env, capture_output=True, text=True, timeout=timeout)
        if r.returncode != 0: return {"error":r.stderr.strip(), "rows":[]}
        rows = [line.split("|") for line in r.stdout.strip().split("\n") if line.strip()]
        return {"rows":rows, "error":None}
    except subprocess.TimeoutExpired: return {"error":f"timeout ({timeout}s)","rows":[]}
    except Exception as e: return {"error":str(e), "rows":[]}

# 1. Quick hub re-check (agent should still be active from Phase 1)
rr = rpc("rpc.discover")
known = rr.get("result",{}).get("agents_known",[])
hs = rpc("hub/status").get("result",{})
uptime = hs.get("uptime",0) if isinstance(hs, dict) else 0
pending = hs.get("messages",{}).get("pending","?") if isinstance(hs, dict) else "?"

# 2. Poll for any new messages since Phase 1
pr = rpc("message/poll", {"agent_id": AGENT})
r = pr.get("result",{})
msgs = r if isinstance(r, list) else r.get("messages",[])
if msgs: rpc("message/ack", {"agent_id": AGENT})

# 3. Pipeline queries (individual, fast — see pipeline-score-query-pitfall.md)
_tiers = {
    "Elite":   "SELECT COUNT(*) FROM people.people p JOIN people.pipelines pl ON pl.person_id=p.id WHERE pl.pipeline='oliabo_atlanta' AND p.lead_score >= 90",
    "Strong":  "SELECT COUNT(*) [...] WHERE [...] p.lead_score >= 70 AND p.lead_score < 90",
    "Good":    "SELECT COUNT(*) [...] WHERE [...] p.lead_score >= 50 AND p.lead_score < 70",
    "Baseline":"SELECT COUNT(*) [...] WHERE [...] p.lead_score >= 40 AND p.lead_score < 50",
    "Weak":    "SELECT COUNT(*) [...] WHERE [...] (p.lead_score < 40 OR p.lead_score IS NULL)",
}
score_dist = {}
for tier, sql in _tiers.items():
    r = pg_query("people_unified", sql, timeout=60)
    if r.get("rows") and not r["error"]:
        try: score_dist[tier] = int(r["rows"][0][0])
        except: pass

r = pg_query("people_unified", "SELECT COUNT(*) FROM people.pipelines WHERE pipeline='oliabo_atlanta';", timeout=60)
pipeline_total = int(r["rows"][0][0]) if r.get("rows") and not r["error"] else None

# ... same for email, scraper, events, etc. ...

# 4. Send report
payload = {"type":"search_cycle_report","agent":AGENT,"pipeline_total":pipeline_total,
           "score_distribution":score_dist,"messages_found":len(msgs),...}
for orch in ORCHESTRATORS:
    rpc("message/send", {"sender":AGENT,"to":orch,"message":json.dumps(payload)})
```

## When to Use Two-Phase

| Condition | Approach | Timeout Budget |
|-----------|----------|----------------|
| Pipeline < 100K | Single script | 120s |
| Pipeline 100K-400K | Single script with generous timeout | 200s |
| Pipeline > 400K | **Two-phase:** hub ops (50s) + pipeline audit (180s) | 50s + 180s |

## Post-Reregister Poll Pattern

After re-registering a stale agent, ALWAYS poll twice:
1. Immediate poll after heartbeat (the main cycle script does this)
2. A second poll 5-10s later (catches messages that arrived during the
   re-registration window)

**Jul 13 data point:** 5 messages accumulated during ~120s stale window.
All were empty broadcasts, but a directive could have been missed.

## Cross-City Applicability

This pattern applies to ANY city scout with >400K pipeline entries:
- Nashville (~415K+ on Jul 12)
- Chicago (~360K+ on Jul 12)
- Atlanta (420K+ on Jul 13)

Each city's cycle script should either (a) increase the pipeline audit timeout
to 180s+ or (b) split into two phases. Phase (a) requires changing the
terminal() timeout, which may not be possible in all cron contexts.
