# Heartbeat Alert Pattern

## Pattern Overview

Cron jobs on SuccessBrianOS write status to `~/.a2a-alert`, which is then read and reported by the agent before being cleared.

## Implementation

**Step 1: Script writes alert**
```python
# In heartbeat/cron scripts
alert_path = Path.home() / ".a2a-alert"
alert_path.write_text(f"""1|# Heartbeat: {timestamp}
2|
3|## Training
4|Training running: step {step}/{max_step}, epoch {percent}%, loss {loss}
5|
6|## System
7|- Tctl: {tctl_temp}°C
8|- Load average: {load_avg}
9|- Memory: {mem_available}MB available
10|
11|## Action Items
12|- Continue monitoring
13|- Report any issues
""")
```

**Step 2: Agent reads and reports**
```bash
# Agent reads the alert file
read_file ~/.a2a-alert
# Extracts and formats key metrics for delivery
```

**Step 3: Clear after reporting**
```python
# After reporting, clear the alert file
write_file ~/.a2a-alert, content=""
```

## Observed: June 27, 2026

- Training status comes from local checkpoint files (not PostgreSQL `training_status` table)
- The heartbeat script at `/home/successbrian/.hermes/profiles/altair/scripts/run_heartbeat.py` handles metric collection
- Status includes: step, epoch percentage, loss, Tctl temp, load average, memory
- Alert file format uses numbered lines with `|` delimiter (unusual but consistent)