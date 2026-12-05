# Oliabo Funnel Events Deployment

Session: 2026-09-19 — deployed/reverified `POST /oliabo/funnel/event` endpoint.

## Service Details

| Field | Value |
|-------|-------|
| Service | `oliabo-funnel-events.service` |
| Status | active, enabled (systemd) |
| Port | 8000 |
| Process | `uvicorn main:app --host 0.0.0.0 --port 8000` |
| Venv | `/home/successbrian/dashboard-api/venv/bin/uvicorn` |
| WorkingDirectory | `/home/successbrian/oliabo-backend` |
| User | successbrian |
| Main file | `/home/successbrian/oliabo-backend/main.py` |

## Endpoints

- `GET /health` — returns `{"status": "ok", "service": "oliabo-funnel-events", "timestamp": ...}`
- `POST /oliabo/funnel/event` — accepts `{tracking_id, event, metadata?}`, inserts into `funnel_events` table, returns `{status, id, tracking_id, event}`
- `GET /oliabo/funnel/events/{tracking_id}` — retrieves recent events for a tracking_id

## DB Table: `ecosystem_central.public.funnel_events`

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL PK | auto-increment |
| tracking_id | TEXT NOT NULL | indexed |
| event | TEXT NOT NULL | open/click/conversion etc |
| metadata | JSONB | default '{}' |
| created_at | TIMESTAMP | default now() |

## Bug Found & Fixed (Sep 19)

**Issue**: `cur.lastrowid` returned `0` after INSERT — API response was `{"id": 0, ...}` but data WAS written correctly to DB.

**Fix**: Changed INSERT SQL to use `RETURNING id` clause:
```python
# Before (broken)
cur.execute("INSERT INTO funnel_events (tracking_id, event, metadata) VALUES (%s, %s, %s)", (...))
event_id = cur.lastrowid  # returns 0

# After (fixed)
cur.execute("INSERT INTO funnel_events (tracking_id, event, metadata) VALUES (%s, %s, %s) RETURNING id", (...))
event_id = cur.fetchone()[0]  # returns actual ID
```

Permanently fixed in `/home/successbrian/oliabo-backend/main.py`. Service restarted after fix.

## Verification Pattern (reusable)

```bash
# Health check
curl -s http://localhost:8000/health

# POST test
curl -s -X POST http://localhost:8000/oliabo/funnel/event \
  -H 'Content-Type: application/json' \
  -d '{"tracking_id":"verify_test","event":"open"}'
# Expected: {"status":"ok","id":<N>,"tracking_id":"verify_test","event":"open"}
# If id is 0, RETURNING clause is missing (bug from 2026-09-19)

# DB check
sudo -u postgres psql -d ecosystem_central -c "SELECT * FROM funnel_events ORDER BY created_at DESC LIMIT 5;"
