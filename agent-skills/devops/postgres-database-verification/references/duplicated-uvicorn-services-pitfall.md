# Duplicated uvicorn services — same venv, different WorkingDirectory

## Symptom

Two systemd services run `uvicorn main:app` from the **same venv** but different **WorkingDirectory** paths, loading **different `main.py` files**. Adding an endpoint to one does NOT affect the other. A health check hitting the wrong port gets 404 even though the endpoint exists on the other service.

## Affected Services (Sep 20 2026)

| Service | Port | WorkingDirectory | main.py |
|---------|------|-----------------|---------|
| `dashboard-api.service` | 8089 | `/home/successbrian/dashboard-api` | `/home/successbrian/dashboard-api/main.py` |
| `oliabo-funnel-events.service` | 8000 | `/home/successbrian/oliabo-backend` | `/home/successbrian/oliabo-backend/main.py` |

Both use the same venv: `/home/successbrian/dashboard-api/venv/bin/uvicorn`. The ExecStart differs only in the WorkingDirectory and port:

```
# dashboard-api.service
ExecStart=/home/successbrian/dashboard-api/venv/bin/python3 -m uvicorn main:app --host 0.0.0.0 --port 8089

# oliabo-funnel-events.service
ExecStart=/home/successbrian/dashboard-api/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
```

## Fix

Always verify which WorkingDirectory each systemd service uses before assuming port=X serves code from directory=Y:

```bash
systemctl show <service> -p WorkingDirectory
systemctl show <service> -p ExecStart
```

When adding a new endpoint, identify the correct service by checking which port the caller expects, then edit the `main.py` in that service's WorkingDirectory, then restart that specific service.

## When This Bites

- A tracker expects `/api/pm/health` on port 8000 but the endpoint was added to `dashboard-api/main.py` (port 8089)
- Debugging a 404 by editing the wrong `main.py` file and restarting the wrong service
- Assuming "port 8000 = dashboard-api" because both use the same venv

## Verification

```bash
# Confirm which service owns port 8000
ss -tlnp | grep ':8000'
# Expected: users:(("uvicorn",pid=...,fd=...)) on port 8000

# Confirm the WorkingDirectory of that service
systemctl show <service-name> -p WorkingDirectory -p ExecStart
```