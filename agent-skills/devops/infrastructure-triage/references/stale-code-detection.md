# Stale Code in Running Process

**Pattern:** Fix applied to source on disk, but error persists because the running process started before the fix.

## Diagnosis
```bash
# Compare process start time vs file modification time
systemctl status <service> --no-pager | grep -E "since|Active"
ls -la /path/to/source.py

# Git: was the fix committed AFTER the process started?
cd /path/to/repo && git log --oneline --since="<start-date>" -- script.py
```

If process `since` < file `Modify` → stale code in memory.

## Fix
```bash
sudo systemctl restart <service>
```

**Always restart after applying a source code fix**, even if the service appears "running." Python loads code at startup — no hot-reload.

## Real Cases

### Aug 5, 2026 — dealsdesk_agent.py
- PID 54020 started Jul 29 (commit 42fe3e1: `EXCLUDED.price` bug)
- Source fixed Aug 4 at 11:34
- Error persisted until manual restart on Aug 5
- `dealsdesk-pipeline.service` (timer-triggered) also needed separate restart

### Detection Pattern — Multiple Services, Same Script
When two systemd services run the same script, BOTH must be restarted after a source fix:
```bash
# Find all services running a script
ps aux | grep <script_name>
# Check which service owns each PID
cat /proc/<PID>/cgroup | grep systemd
# Restart each service that owns a process
```

## Pitfalls
- Python has no hot-reload. Every process must be restarted individually.
- Multiple services may run the same script — check cgroups to find them all.
- `git log --since` is a fast way to confirm the fix timeline.
