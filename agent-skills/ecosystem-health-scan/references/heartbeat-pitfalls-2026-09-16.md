# Heartbeat Check Pitfalls (Sep 16 2026)

Lessons from the :30-past-the-hour ecosystem analysis session. Supplements heartbeat-check-protocol.md.

## 1. Inline Python breaks for Redis pushes

`execute_code` and `terminal` both fail when passing multi-statement Python inline:
```bash
# THIS FAILS — bash parses parenthetical as shell syntax
python3 -c "import redis, json; r = redis.Redis(host='127.0.0.1', password='...'); r.lpush(...)"
# bash error: syntax error near unexpected token `('
```

**Fix**: Write script to `/tmp/push_outbox.py` first, then run:
```bash
python3 /tmp/push_outbox.py
```
Affects any Python with imports, object construction, or method chains.

## 2. Agent name matching in outbox queries

`meghan` and `meghan-alpha` are SEPARATE agents in `successbrian_outbox`. `agent='meghan'` does NOT find `meghan-alpha`. Always query both when checking agent activity. A silent agent may be schedule-dependent (check Brian's calendar), not stalled.

## 3. AnythingLLM health endpoint

AnythingLLM on `:3000` returns HTML (UI page) on `/api/v1/health`, not JSON. A 200 confirms server is up. For programmatic checks use `/api/v1/document/list` (returns JSON, 401 without API key = alive).

## 4. PostgreSQL dual-port (TCP)

PostgreSQL cluster listens on BOTH 5432 and 6432 (TCP). Both accept `PGPASSWORD=Succe55Brian!2026` with `-h 127.0.0.1`. However `psql` without `-h` tries Unix socket on PGPORT port, fails on 6432 (no socket dir). Always use `-h 127.0.0.1` regardless of port.
