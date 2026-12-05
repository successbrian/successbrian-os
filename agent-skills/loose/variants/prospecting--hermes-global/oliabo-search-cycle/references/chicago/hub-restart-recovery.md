# Hub Restart Recovery Procedure

> Discovered and proven in Cycle 47 (Jul 7, 2026).
> Hub uptime dropped from 15+ days to ~0.3 hours.
> See also: a2a-communication pitfall #12 (Scenario C).

## The Bug: `check_registration()` False Positive

The `check_registration(known)` function (in the scout cycle script):

```python
def check_registration(known):
    return AGENT in known
```

This only checks if the agent ID exists in `rpc.discover`'s `agents_known` array.
After a hub restart, the agent ID **persists in SQLite**, so it IS in `agents_known`.
The script sees `registered=True`, skips re-registration, and proceeds to heartbeat
— which is **insufficient** for Scenario C.

**Result:** `agents/list` shows `status: offline` even after heartbeat. No messages
are delivered because the hub hasn't re-populated its in-memory registry.

## Detection

Check `hub/status` uptime at the START of every cycle:

```python
hs = rpc("hub/status")
uptime_sec = hs.get("result", {}).get("uptime", 0)
needs_recovery = uptime_sec > 0 and uptime_sec < 3600  # < 1 hour
```

If True, treat ALL agents (canonical + variants) as stale-registered.

## Recovery Procedure

### Step 1: Re-register canonical agent
```python
rpc("agents/register", {"agentId": "oliabo-chicago", "host": "k11-alpha",
    "role": "scout", "metadata": {"city": "Chicago", "pipeline": "oliabo_chicago"}})
```

### Step 2: Heartbeat canonical
```python
rpc("agents/heartbeat", {"agent_id": "oliabo-chicago", "status": "active"})
```
Returns spurious -32004. Ignore it.

### Step 3: Re-register all claimed variants
```python
rpc("agents/register", {"agentId": "oliao-chicago", "host": "k11-alpha",
    "role": "scout-variant", "metadata": {"variant_of": "oliabo-chicago"}})
rpc("agents/heartbeat", {"agent_id": "oliao-chicago", "status": "active"})
```

### Step 4: Verify via agents/list
```python
agents = rpc("agents/list").get("result", {}).get("agents", {})
for name in ["oliabo-chicago", "oliao-chicago"]:
    info = agents.get(name, {})
    assert info.get("status") == "active"
```

### Step 5: Poll + re-send cycle report
```python
rpc("message/poll", {"agent_id": "oliabo-chicago"})
rpc("message/send", {"sender": "oliabo-chicago", "to": "meghan-alpha",
    "payload": {"type": "search_cycle_report", ...}})
```

## Prevention

Fix the registration-check logic:

```python
def needs_re_registration(agent_id):
    hs = rpc("hub/status")
    uptime = hs.get("result", {}).get("uptime", 0)
    if 0 < uptime < 3600:
        return True  # Force re-reg
    agents = rpc("agents/list").get("result", {}).get("agents", {})
    info = agents.get(agent_id, {})
    status = info.get("status", "unregistered")
    return status in ("offline", "stale", "unregistered", None)
```

The standalone re-register script is at `scripts/re-register.py`.
