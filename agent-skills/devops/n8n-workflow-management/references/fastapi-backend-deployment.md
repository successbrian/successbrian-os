# FastAPI Backend Service Deployment Reference

Session-specific detail for deploying Python HTTP backend services that n8n calls via HTTP Request nodes.

## Context
- Deployed: `oliabo-funnel-events` FastAPI service on Node-Alpha (K11-ALPHA, 100.118.53.47)
- Endpoint: `POST /oliabo/funnel/event` accepting `{tracking_id, event}` JSON
- Persists to: `ecosystem_central.public.funnel_events`
- Service: bare-metal systemd (`oliabo-funnel-events.service`), NOT Docker
- Port: 8000

## Deployment Pattern
1. Create service directory: `/home/successbrian/oliabo-backend/`
2. Write `main.py` with FastAPI app + psycopg2 DB connector
3. Create systemd unit at `/etc/systemd/system/oliabo-funnel-events.service`:
   ```ini
   [Service]
   Type=simple
   User=successbrian
   WorkingDirectory=/home/successbrian/oliabo-backend
   ExecStart=/home/successbrian/dashboard-api/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
   Restart=always
   RestartSec=5
   Environment=DB_HOST=127.0.0.1
   Environment=DB_NAME=ecosystem_central
   Environment=DB_USER=successbrian
   Environment=PYTHONUNBUFFERED=1
   ```
4. `systemctl daemon-reload && systemctl enable --now <service>`
5. Verify with curl to `/health` and POST to the event endpoint

## Critical Pitfall: venv Dependency Mismatch
The `dashboard-api` venv had `fastapi` and `uvicorn` but was missing `psycopg2`. The service started but the endpoint was unreachable on port 8000 because the DB connector import failed at module load time.

**Fix**: Install the missing package in the exact venv used by the service:
```bash
/home/successbrian/dashboard-api/venv/bin/python3 -m pip install psycopg2-binary 2>&1
```

**Verification before deploy**:
```bash
/home/successbrian/dashboard-api/venv/bin/python3 -c "import fastapi, uvicorn, psycopg2; print('All deps OK')"
```

## Verification Script Pattern
```bash
#!/bin/bash
set -euo pipefail
systemctl is-active --quiet oliabo-funnel-events.service
curl -s http://localhost:8000/health | grep -q '"status":"ok"'
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:8000/oliabo/funnel/event -H "Content-Type: application/json" -d '{"tracking_id":"test","event":"open"}')
test "$HTTP_CODE" = "200"
psql -h localhost -U successbrian -d ecosystem_central -tAc "SELECT COUNT(*) FROM funnel_events WHERE tracking_id='test';" | grep -q '^1$'
```

## Verification Results (2026-09-18)
- Service active: ✅
- HTTP 200 on POST: ✅
- Response contains expected `tracking_id` and `status`: ✅
- DB record inserted: ✅
