# Systemd Crash-Loop Diagnosis (verified 2026-09-30)

Two long-running crash loops were found and fixed on K11-Alpha. Both had been
silently failing for days because `Restart=on-failure/always` masks the failure:
the unit briefly enters `active` then dies, over and over, with no `--failed`
entry to flag it. A crash-looping service can hammer the box (tens of thousands
of restarts) while looking "up" from a casual glance.

## Cheap first-line detector: NRestarts

```bash
systemctl show -p NRestarts <unit>
```

- Tens of thousands (e.g. 28,000 / 55,000) = has been crash-looping for **days**.
- A stable counter over ~15s = fixed.
- This is the fastest way to find crash loops: iterate every `active` service and
  check NRestarts, OR scan for units stuck in `activating`/`deactivating`:
  `systemctl list-units --no-pager | grep -Ei 'activating|deactivating|failed'`.

## Root cause 1 — orphaned process holds the port ("Address already in use")

- Symptom: `journalctl -u <svc> -n 20` → `OSError: [Errno 98] Address already in use`.
- The port is bound by a **detached/orphaned** process — started manually or by a
  now-dead systemd instance, now parented to PID 1 — so the managed unit can never
  bind and loops forever.
- Find the squatter:
  ```bash
  ss -tlnp | grep :PORT          # or: fuser -v PORT/tcp
  cat /proc/<pid>/cmdline        # confirm it's the same script -> orphan
  ```
- Fix: `kill <pid>`. The `Restart=on-failure` loop self-heals on the next
  auto-restart and binds cleanly. **No `systemctl restart` needed** (it may
  require sudo and isn't necessary — the loop does the restart).
- Case: `email-tracking.service` (Oliabo Outreach Tracking, port 8090) —
  ~55,302 restarts; an orphaned `tracking_service.py` had held 8090 since Sep 27.

## Root cause 2 — ExecStart python lacks the script's deps (ModuleNotFoundError)

- Symptom: `journalctl -u <svc> -n 20` → `ModuleNotFoundError` (e.g. `psycopg2`).
- The hermes venv (`/home/successbrian/.hermes/hermes-agent/venv/bin/python`)
  has **NO psycopg2**. Any unit whose ExecStart uses that python while the script
  imports psycopg2 crash-loops forever.
- Fix: switch ExecStart to `/usr/bin/python3` (system python3 has psycopg2), then
  `systemctl daemon-reload` + restart — or just let `Restart=always` pick up the
  new ExecStart on the next cycle.
- Case: `autonomous-huddle-executor.service` — ~28,365 restarts.

## Verification after a fix

```bash
systemctl show -p NRestarts <unit>          # stable over ~15s
systemctl show -p ActiveState,SubState,PID <unit>   # active/running, new PID
ss -tlnp | grep :PORT                        # bound by the NEW systemd-managed PID
```
