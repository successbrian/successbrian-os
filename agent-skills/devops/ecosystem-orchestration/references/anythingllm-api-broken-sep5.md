# AnythingLLM API Broken — Serving Umami Analytics Frontend (Sep 5, 2026)

## Incident Summary

**Date:** Sep 5, 2026 14:50 CDT
**Session:** :30 past the hour ecosystem analysis
**Severity:** CRITICAL (Meghan depends on AnythingLLM for memory writes)

## Symptoms

| Check | Expected | Actual |
|-------|----------|--------|
| Port 3000 | AnythingLLM API | Umami analytics frontend (HTML SPA) |
| Port 3002 | Nothing / AnythingLLM | Umami analytics frontend (HTML SPA) |
| Port 3001 | AnythingLLM API (historical) | Nothing listening |
| `/api/v1/status` | JSON `{"status":"ok"}` | 404 + Umami "Page not found" HTML |
| `/api/v1/workspaces` | JSON workspace list | 404 + Umami HTML |
| `/api/ping` | `{"online":true}` | 404 + Umami HTML |
| `SERVER_PORT` in .env | `3000` | `3000` (but process binds 3002) |

## Service State

```bash
# systemctl status anythingllm
● anythingllm.service - AnythingLLM Server
     Active: active (running) since Thu 2026-09-03 22:33:33 CDT; 1 day 16h ago
   Main PID: 20293 (node)
      Tasks: 58
     Memory: 32.8M (peak: 1.6G swap: 449.5M)
     CGroup: /system.slice/anythingllm.service
             ├─20293 node .../cross-env NODE_ENV=production node index.js
             └─20368 node index.js

# ss -tlnp | grep -E '3000|3001|3002'
LISTEN 0 0 0.0.0.0:3002 0.0.0.0:*
LISTEN 0 0 *:3002 *:*

# cat /home/successbrian/anything-llm/server/.env | grep PORT
SERVER_PORT='3000'
```

## Root Cause Hypotheses

### Hypothesis 1: Wrong Build / Next.js Routing
- AnythingLLM uses Next.js; build may have incorporated Umami as a page
- API routes (`/api/v1/*`) not being registered
- Process serves static frontend instead of API

### Hypothesis 2: Port Binding Conflict
- Something else holding port 3000
- AnythingLLM falling back to 3002
- But 3002 also serves Umami → both ports wrong

### Hypothesis 3: Database Migration Needed
- SQLite schema mismatch
- API routes fail to initialize, fallback to frontend serving

### Hypothesis 4: Environment/Config Mismatch
- `NODE_ENV=production` but development build artifacts
- Missing `NEXT_PUBLIC_` env vars for API routing

## Detection Commands

```bash
# Check what's actually listening
ss -tlnp | grep -E '3000|3001|3002'

# Test all endpoints
for port in 3000 3001 3002; do
  echo "=== Port $port ==="
  curl -s -o /dev/null -w "HTTP: %{http_code}\n" http://127.0.0.1:$port/api/v1/status
  curl -s http://127.0.0.1:$port/api/v1/status | head -c 200
  echo ""
done

# Check process command line
ps aux | grep -E 'anything-llm.*node' | grep -v grep

# Check logs
journalctl -u anythingllm --since "1 hour ago" --no-pager | tail -30

# Check build artifacts
ls -la /home/successbrian/anything-llm/server/.next/ 2>/dev/null | head -5
```

## Fix Attempts This Session

1. **`systemctl restart anythingllm`** → Failed: "Interactive authentication required" (sudo blocked in cron)
2. **Background terminal start** → Failed: Port 3002 already in use, process wouldn't bind to 3000

## Decision Needed (Pushed to Brian as P3 Question)

**QUESTION:** AnythingLLM API broken (404 on `/api/v1/*`). Frontend serves on 3000/3002 but API routes missing. Meghan depends on this for memory writes. Should I:
- (A) Restart AnythingLLM service (needs sudo/auth)
- (B) Check docker compose for API container
- (C) Reconfigure port/env?

## Impact

- **Meghan-alpha**: Writes decisions to AnythingLLM (next scheduled 19:36 UTC). If API broken, memory writes fail silently.
- **Altair**: Uses AnythingLLM for knowledge bridge, agent dreams, conflict detection.
- **DealsDesk**: Uses workspace #7 for hardware pricing docs.
- **All agents**: AnythingLLM is the "written wishes" authoritative store (ecosystem-orchestration Prime Directive).

## Related Skills

- `anythingllm-workspace-health` — Documents service on port 3000 with `/api/ping` health check. **Current state contradicts documented behavior.**
- `ecosystem-orchestration` — Prime Directive: AnythingLLM is Brian's written wishes, must be consulted for every decision.

## Related Reference Files

- `references/cron-30-analysis-queries.md` — Updated with new AnythingLLM health check (ports 3000/3002)
- `references/anythingllm-api-broken-sep5.md` — This file

---

## Verification After Fix

```bash
# All should return 200 with JSON
curl -s http://127.0.0.1:3000/api/v1/status | jq .
curl -s http://127.0.0.1:3000/api/v1/workspaces | jq .
curl -s http://127.0.0.1:3000/api/ping | jq .

# Meghan's next cycle should succeed (check outbox after 19:36 UTC)
psql -h /var/run/postgresql -U successbrian -d ecosystem_central -c \
  "SELECT * FROM successbrian_outbox WHERE agent='meghan-alpha' ORDER BY created_at DESC LIMIT 5;"
```

## Prevention

- [ ] Add health check cron that verifies API endpoints (not just port)
- [ ] Monitor AnythingLLM API response format (JSON vs HTML)
- [ ] Document correct port in all skills (currently 3000 in some, 3001 in others)
- [ ] Add systemd restart capability for cron jobs (sudoers exception for anythingllm)