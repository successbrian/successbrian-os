# Verify Idle-by-Design Protocol (Sep 16 2026)

## When the enrichment-service-monitor reports a service inactive with 0 pending tasks

### Step 1: Trust the monitor's decision
Do NOT manually start the service. The monitor already checked `people_unified.people.tasks` for pending work and found 0.

### Step 2: PGREP orphan check
Cross-check for processes running outside systemd: `pgrep -af '<process_name>'` then `ps -o pid,ppid,cmd -P <PID>`. PPID=1 means orphaned from a previous launch, outside systemd control.

### Step 3: If orphans found with 0 pending tasks
Flag for review. They consume CPU/RAM but aren't processing new work. Determine if they're from a legitimate alternate launch mechanism or stale.

### Step 4: If no orphans and 0 pending tasks
Service is correctly idle by design. No action needed.

### Step 5: If Brian requests the service running
Explicitly start it per Brian's direction, but note that if 0 pending tasks, it will likely exit gracefully again after the queue check.

## Sep 16 23:10 Example
- Monitor: vera_enricher inactive, 0 pending vera_enrich tasks → correctly idle
- PGREP: PID 21304 running (--sleep 300, PPID=1, orphaned) → flagged for review
- Action: Did NOT start duplicate; left orphan running (separate mechanism, stable)
- Result: All 68 services healthy, 0 restarts, ~5s cycle
