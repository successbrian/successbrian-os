# Missing Cron Entry Detection — Sep 4 2026 Pattern

## Problem

A cron-layer job appears "healthy" (scheduler reports last_status: ok, system cron exists) but the actual Python script that should run on a schedule has **no cron entry at all** — it was never registered in the system crontab.

This is a **Layer 1 variant of the two-layer cron bug**: not stale timestamps, not wrong script filename, but *completely absent registration*.

## Real-World Example (Sep 4, 2026)

`vera_task_generator.py` was NOT running. No cron entry existed. The system crontab had entries for `holehe_task_generator.py` but not `vera_task_generator.py`.

### Detection

```bash
# Check if the script has a cron entry
crontab -l | grep vera_task_generator
# Returns nothing if missing

# Broader: check all python scripts in the workspace
for script in /home/agents/workspace/*.py; do
  name=$(basename "$script" .py)
  if ! crontab -l 2>/dev/null | grep -q "$name"; then
    echo "MISSING CRON: $name"
  fi
done
```

### Fix

1. **Start the process immediately** (don't wait for the next cron cycle):
   ```bash
   python3 /home/agents/workspace/vera_task_generator.py &
   ```

2. **Add cron entry** (`crontab -e`):
   ```
   */15 * * * * /usr/bin/python3 /home/agents/workspace/vera_task_generator.py >> /var/log/vera_task_generator.log 2>&1
   ```

3. **Fix watchdog** to monitor BOTH generators:
   ```bash
   # Watchdog should check both:
   pgrep -f holehe_task_generator.py || echo "holehe_down"
   pgrep -f vera_task_generator.py || echo "vera_generator_down"
   ```

## How This Differs From Other Layer 1 Variants

| Variant | Symptom | Root Cause | Detection Command |
|---------|---------|------------|-------------------|
| Stale last_run_at | `last_run_at` is days old, scheduler reports ok | Cron entry deleted/missing | `crontab -l \| grep <script>` |
| Wrong script field | Hermes jobs.json `script` field doesn't match real file | AI agent edited jobs.json incorrectly | `ls $(workdir)/$(script_field)` |
| **Missing cron entry** | No cron entry exists for a script that should run | Never registered in crontab | **`crontab -l \| grep <script>`** |
| Wrong table query | Followup job queries non-existent/phantom table | Schema drift in cron prompt | `EXPLAIN SELECT ... FROM <table>` |

## Prevention

- **All Layer 2 scripts must have a matching Layer 1 cron entry.** The cron-monitoring-reference skill's heartbeat monitoring catches stale heartbeats but not missing registration.
- **Watchdog must monitor both generators.** After fixing one, verify the watchdog covers both `holehe_task_generator` and `vera_task_generator`.
- **Add cron-registration check to the daily health check.** A simple `crontab -l | grep <script>` for each known task generator prevents this class of bug.

## See Also

- `two-layer-cron-bug-pattern` — the umbrella skill for all Layer 1 + Layer 2 cron bugs
- `cron-monitoring-reference` — heartbeat monitoring patterns and session findings