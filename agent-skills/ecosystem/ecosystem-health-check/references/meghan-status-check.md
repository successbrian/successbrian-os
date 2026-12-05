# Meghan Status Check — Correct Diagnostic Path

**Discovered**: Sep 19 2026 — `successbrian_outbox WHERE agent='meghan'` returns STALE data (last entry Sep 18 06:30, 12+ hours old). This gives FALSE NEGATIVE on Meghan's actual status.

## Why

Meghan does NOT write to `successbrian_outbox`. Her pipeline is:
- **Reads from**: Redis `alpha:inbox` (host: 100.118.196.66, password: `mavity-pipeline-2026`)
- **A2A hub**: http://127.0.0.1:18087 — check `/agent/meghan-alpha/messages?status=pending` and `/agent/meghan-alpha/heartbeat`
- **DB writes**: `intel_buffer` in `leads_db` (PG_USER: `gamma_fleet`, PG_PASS: `gamma_access_2026`)

## Correct Status Check (cron mode)

```bash
# 1. A2A hub — is she registered and responding?
curl -s -m 5 "http://127.0.0.1:18087/agent/meghan-alpha/heartbeat"
curl -s -m 5 "http://127.0.0.1:18087/agent/meghan-alpha/messages?status=pending"

# 2. Her Redis inbox — any pending messages?
redis-cli -h 100.118.196.66 -a 'mavity-pipeline-2026' LLEN alpha:inbox

# 3. Process check — is she running?
ps aux | grep -E "meghan_alpha|meghan_processor" | grep -v grep

# 4. CPU idle detection — running but no CPU = stalled
ps -p $(pgrep -f meghan_processor) -o pid,rss,etime,pcpu 2>/dev/null
```

## Stalled Meghan Detection

Meghan is STALLED when ALL of these are true:
- A2A heartbeat returns empty/no response
- `alpha:inbox` LLEN = 0
- Process running but CPU% near 0 over 5+ minutes
- `successbrian_outbox WHERE agent='meghan'` has entries older than 6h (THIS IS EXPECTED — it's her historical log, not live status)

**Do NOT diagnose Meghan as healthy based on `successbrian_outbox` alone.** Her last entry there will always lag.
