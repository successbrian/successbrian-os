# Gamma Connectivity Optimization — 2026-09-13

## Context
Goal: Reroute Gamma's Python workers from Node Zero SSH tunnel to direct Tailscale path to Alpha (100.118.53.47:5432), removing unnecessary Node Zero SOCKS proxy dependency.

## Topology Before
- **Gamma** → SSH SOCKS proxy on **Node Zero (100.118.196.66):1080** → **Alpha (100.118.53.47:5432)**
- Tailscale installed on all nodes
- SSH tunnel created by `ssh -D 0.0.0.0:1080 -f -N root@100.118.196.66` or similar

## What Was Found

### 1. Direct PostgreSQL Connectivity Works
```bash
psql "host=100.118.53.47 port=5432 dbname=ecosystem_central user=successbrian" -c "SELECT 1;"
# Returns (1,) — direct Tailscale connection successful
```

### 2. Active SOCKS Proxy on Port 1080 (Killed)
```bash
ss -tlnp | grep :1080
# LISTEN 0      0                            [::1]:1080             *:*    users:((ssh,pid=42275,fd=4))
kill 42275
# Port 1080 freed
```

### 3. Redis Configuration Issue in systemd
`gamma-worker.service` had `Environment=REDIS_HOST=100.118.196.66` (Node Zero) but Redis runs locally on Alpha at `127.0.0.1:6379`.

### 4. Script Fallback Logic
`email_tracker.py` has:
```python
USE_REMOTE = False
# Falls back to `tailscale ssh` if direct connection fails
```
Currently works because direct connection succeeds.

### 5. No Tunnel Autostart Found
- No systemd service recreating SSH tunnel
- No cron jobs with `ssh -D`
- The proxy was likely started manually or by a transient process

## Files Needing Update
- `/etc/systemd/system/gamma-worker.service` — Change `REDIS_HOST=100.118.196.66` → `REDIS_HOST=127.0.0.1`

## Commands to Complete Fix
```bash
# 1. Update systemd unit
sed -i 's/REDIS_HOST=100.118.196.66/REDIS_HOST=127.0.0.1/' /etc/systemd/system/gamma-worker.service

# 2. Reload and restart
systemctl daemon-reload
systemctl restart gamma-worker.service

# 3. Verify
systemctl status gamma-worker.service
ss -tlnp | grep :1080 || echo "Port 1080 clean"
```

## Key Takeaway for Future Migrations
**Always check systemd Environment= directives**, not just script config. The script (`gamma_worker.py`) reads `os.getenv("REDIS_HOST", "100.118.196.66")`, but the systemd unit overrides it. Both must be updated.