# Redis Inbox → A2A Bridge: Daemonization & Fork Pitfall

## Symptom

The bridge daemon (`redis-inbox-a2a-bridge.py`) starts successfully but logs stop after the daemonization line. `ps aux` shows it running but log file hasn't advanced in hours. To an operator, the process looks dead — no new messages forwarded, no errors logged.

## Root Cause

The script uses `os.fork()` twice to daemonize (backgrounds itself, detaches from parent session):

```python
pid = os.fork()
if pid > 0:
    sys.exit(0)  # parent exits
os.setsid()
pid = os.fork()
if pid > 0:
    sys.exit(0)  # first child exits
```

The problem: the log file handle (`LOG_FILE = "/tmp/redis-inbox-a2a-bridge.log"`) was opened by the parent process. After the **second** fork, the grandchild process inherits this file descriptor, but the Python file buffer may be flushed, and subsequent writes go to a detached fd that's no longer flushing reliably. In practice, `with open(LOG_FILE, "a")` in the log() function uses a DIFFERENT file descriptor than the parent's, but the parent's buffered writes never made it to disk — or the child's writes land in a buffer that's never synced.

Additionally, if the parent had already opened the log file before forking, the child's `open(LOG_FILE, "a")` opens a NEW file descriptor that points to the same inode, but the parent's buffered data (from the startup log messages) may not have been flushed before the fork, so they're lost.

## Why It Matters

Without logs, diagnosing the bridge is impossible:
- You can't tell if it's polling Redis
- You can't tell if A2A hub calls succeed or fail
- You can't tell if it received messages and forwarded them
- You only notice it's broken when Brian complains "Meghan isn't responding"

## Fix Options

### Option A: Don't Daemonize (Simplest)

Remove the daemonization entirely. Run under systemd (which daemonizes for you) or via `nohup` + `background=true`:

```python
# Delete lines 157-166 (the fork + setsid daemonization)
# Just call main() directly:
if __name__ == "__main__":
    main()
```

Then run as a systemd service with `Restart=always` — systemd handles the daemonization and stdout/stderr capture.

### Option B: Reopen Log After Fork

Add a log handle reopen after the second fork, before entering the main loop:

```python
# After second fork:
import sys
sys.stdout.close()
sys.stderr.close()
# Reopen log
with open(LOG_FILE, "a") as f:
    f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Daemon started (PID {os.getpid()})\n")
```

But this doesn't fix the `log()` function using its own `with open()` — those writes go to a different fd anyway. The real fix is to use a persistent file handle that's opened AFTER daemonization.

### Option C: Use a Persistent File Handle (Recommended for daemonized scripts)

Open the log file handle ONCE after daemonization, and keep it open:

```python
_log_file = None

def log_init():
    global _log_file
    _log_file = open(LOG_FILE, "a", buffering=1)  # line-buffered

def log(msg):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    _log_file.write(f"[{ts}] {msg}\n")
    _log_file.flush()

# In main():
log_init()
# ... rest of the loop
```

## Current Status (Jul 20, 2026)

The bridge at `/home/successbrian/scripts/redis-inbox-a2a-bridge.py` still uses the fork-daemonization pattern. PID 8019 has been running since 06:45 with no log updates after startup. The fix has NOT been applied yet.
