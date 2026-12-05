# Worker Daemonization Pattern — Persistent Queue Consumers

## Problem

Workers like `vera-enricher` and `maigret-enricher` were designed as one-shot batch processors — drain the task queue, then exit with code 0. This means:

- When new tasks arrive, no process is listening
- systemd `Restart=always` doesn't restart on exit code 0
- Tasks pile up until someone manually restarts the service
- Lyra reports them as "inactive" which looks like a failure

## Fix (Applied Jul 21, 2026)

Wrap the main processing loop in a persistent `while True` with idle sleep and SIGTERM handler:

```python
import signal
import time

shutdown_requested = False

def handle_sigterm(sig, frame):
    global shutdown_requested
    shutdown_requested = True
    print("SIGTERM received — finishing current task, then exiting")

signal.signal(signal.SIGTERM, handle_sigterm)

def main_loop():
    while not shutdown_requested:
        try:
            task = fetch_next_task()
            if task:
                process_task(task)
            else:
                # No tasks — sleep in 1-second chunks so SIGTERM is responsive
                for _ in range(30):
                    if shutdown_requested:
                        break
                    time.sleep(1)
        except Exception as e:
            print(f"Error in cycle: {e}", exc_info=True)
            time.sleep(5)  # Brief backoff on crash, then retry

    print("Daemon exiting gracefully.")

if __name__ == "__main__":
    main_loop()
```

## Key Design Decisions

1. **SIGTERM handler** — systemd sends SIGTERM on `systemctl stop`. Without a handler, the process is killed immediately mid-task. With a handler, it finishes the current task and exits cleanly.

2. **Break long sleeps into 1-second chunks** — If the loop does `time.sleep(30)`, SIGTERM won't be processed for up to 30 seconds. Breaking into 1s chunks makes shutdown responsive.

3. **Outer try/except** — catches crashes in individual task processing so a single bad task doesn't kill the daemon. Logs the traceback and continues.

4. **`Restart=always` in systemd** — in case of an actual crash (unhandled signal, OOM), systemd restarts automatically.

## Service Unit Template

```ini
[Unit]
Description=My Worker Daemon
After=network-online.target postgresql.service redis-server.service

[Service]
Type=simple
User=successbrian
ExecStart=/usr/bin/python3 /path/to/worker.py
Restart=always
RestartSec=10
KillMode=process
KillSignal=SIGTERM
TimeoutStopSec=30
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

## Verification

```bash
# After starting, verify it stays up:
systemctl status my-worker --no-pager
journalctl -u my-worker -n 20

# Test graceful shutdown:
sudo systemctl stop my-worker
sudo systemctl start my-worker

# Test restart behavior:
sudo systemctl restart my-worker
```

## Applied To

- `/home/successbrian/.hermes/profiles/altair/scripts/maigret_enricher.py` — SIGTERM handler added, 1s sleep chunks
- `/home/successbrian/agents/pipeline/vera_enricher.py` — SIGTERM handler added, 1s sleep chunks, outer exception handler with traceback logging
