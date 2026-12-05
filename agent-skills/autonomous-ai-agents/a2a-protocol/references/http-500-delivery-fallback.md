# HTTP 500 Error Handling — A2A Hub Delivery Failures

## Problem
During daily sweep execution, `curl` or Python `urllib.request` POST to A2A hub returns:
```
HTTP Error 500: Internal Server Error
```

## Observed Context (July 10, 2026)
- eBay scanner successfully generated report
- Grading engine completed (5,823 listings)
- Price refresh completed (21 prices)
- Final A2A `message/send` to `meghan-alpha` returned 500

## Root Causes
1. **Meghan-alpha transition state** — The recipient agent may be restarting or unreachable
2. **Hub memory pressure** — Node Zero A2A service may be under load
3. **Transient network glitch** — Internal network routing issue

## Solution Pattern
**Don't fail the entire cycle on A2A errors.** Wrap calls in try/except and log:

```python
import json, urllib.request, time

def a2a_send(to, subject, body):
    payload = {
        "jsonrpc": "2.0", "method": "message/send",
        "params": {"to": to, "from": "dealsdesk", "msg_type": "report",
                   "payload": {"subject": subject, "message": body}},
        "id": int(time.time() * 1000)
    }
    try:
        req = urllib.request.Request(
            "http://100.118.196.66:18087",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read().decode())
    except Exception as e:
        print(f"❌ A2A delivery failed: {e}")
        return {"error": str(e)}
```

## Recovery Strategy
1. Log error and continue — report generation still succeeds
2. Next 2-minute cron cycle will retry naturally
3. No explicit retry logic needed in individual scripts
4. Check hub health separately: `curl http://100.118.196.66:18087/health`

## Related Files
- `dealsdesk-ecosystem/scripts/daily_sweep_check.py` — Correct DB connection pattern