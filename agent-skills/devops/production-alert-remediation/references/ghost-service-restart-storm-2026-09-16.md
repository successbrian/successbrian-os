# Ghost-Service Restart Storm — Lyra lyra_15min_health.py (2026-09-16)

## What happened
From ~21:58 CDT the ecosystem logged a `[WARN] Failed to restart <svc>` alert every
~15 min, in `altair.agent_dreams` with `agent_name='brian'`, `dream_type='alert'`,
summary `[WARN] Failed to restart pgbouncer` / `n8n` / `sbos-autonomous-monitor`.
Brian woke and asked "have you been more autonomous?" — investigation revealed the
storm was a misconfigured watchdog, NOT a real outage.

## Generator
`/home/successbrian/.hermes/profiles/lyra/scripts/sbos/lyra_15min_health.py`
(runs via cron `--once`). It calls `health_check()` then for each `service_down:<svc>`
issue runs `systemd_control("restart", svc)` and on failure calls
`alert("warn", f"Failed to restart {svc}", "brian")` — which is why the alert lands
under agent_name `brian`.

## The three stacked faults

### 1. Ghost service names — `health_check.py` line 31
```python
services = ["sbos-autonomous-monitor", "sbos-autonomous-executor", "pg-outbox-bridge", "n8n", "pgbouncer"]
```
- `sbos-autonomous-monitor` — no such unit. Real unit is `sbos-autonomous-executor`
  (also in the list). `sudo systemctl list-unit-files | grep -i sbos-autonomous` shows
  only `sbos-autonomous-executor.service`.
- `n8n` — `systemctl cat n8n` → "No files found for n8n.service". n8n lives on
  Node Zero (srv1485029), not K11-ALPHA. This is a cross-node ghost.

### 2. Missing sudo — `systemd_control.py` line 18
```python
r = subprocess.run(f"systemctl {action} {unit} 2>&1", shell=True, ...)
```
No sudo, so polkit rejects with `Interactive authentication required`.
`sudo -n true` succeeds (passwordless sudo IS available for successbrian) — the
script simply never uses it. `--user` scope also fails headless:
`systemctl --user list-units` → `Failed to connect to bus: No medium found`.

### 3. pgbouncer double-instance
- 21:58:52 a `systemctl restart pgbouncer` SIGTERM'd the systemd-managed copy
  (Main PID 38745) and the new start was blocked → unit left `failed`.
- Meanwhile a separate pgbouncer (PID 36919) kept serving port 6432 the whole time.
- `sudo systemctl start pgbouncer` failed with `unix socket is in use, cannot continue`
  because that orphan still held the socket.
- Reality check: `sudo ss -tlnp | grep ':6432'` → `users:(("pgbouncer",pid=36919,fd=6))`.
  Postgres was fine and 6432 was being served — the "outage" was cosmetic.

## Confirm-before-act summary
- `systemctl is-active <nonexistent>` returns `inactive` (not `unknown`) → ghost reads as "down".
- A unit that reads `failed` can still be serving traffic via an orphan process.
- The fix is three small edits to Lyra's script (drop two ghost names, add sudo,
  reconcile the orphan pgbouncer) — NOT restarting services, which was what the
  watchdog kept failing to do.

## Where the alerts live
```sql
SELECT to_char(created_at,'HH24:MI')||' | '||left(summary,90)
FROM altair.agent_dreams
WHERE dream_type='alert' AND summary LIKE '%Failed to restart%'
ORDER BY created_at DESC;
```
