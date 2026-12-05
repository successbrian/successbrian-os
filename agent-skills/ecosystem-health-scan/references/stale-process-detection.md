# Stale Process Detection — Sep 16 2026

## Pattern: Systemd Service Shows Active, Process Is Stuck

**CONFIRMED Sep 16 2026**: thatsthem_scraper@1.service and @2.service both showed `active (running)` in systemd while underlying processes had been stuck for 5+ days with near-zero CPU.

### Detection Method
```bash
# Step 1: Find PIDs
ps aux | grep -E 'vera_enricher|thatsthem' | grep -v grep

# Step 2: Check elapsed time + CPU (THE REAL HEALTH SIGNAL)
ps -p <PID> -o pid,etime,%cpu,%mem,stat,cmd

# Interpretation:
#   8-04:26:10 elapsed, 0:03 CPU  = ZOMBIE (process alive but never runs)
#   5-15:56:31 elapsed, 1:25 CPU  = FROZEN (process alive but stopped)
#   0:05 elapsed, 50% CPU        = HEALTHY (actively processing)
```

### Red Flags
- Elapsed time > 1 hour with CPU < 0.1% → likely stuck
- Elapsed time > 12 hours with CPU < 1% → definitely stuck
- Elapsed time > 1 day → confirm whether intentional or stuck

### Why This Happens
- Python processes with --sleep flags appear alive between cycles but should show periodic CPU spikes
- If CPU is zero across multiple cycles, the process crashed silently without exiting
- systemd reports active because process hasn't exited — doesn't distinguish running from hung

### Prevention
- Add cron job checking process CPU usage; restart if below threshold
- Cross-reference with Mavity Watchdog A2A alerts (~/.a2a-alert)
- Monitor log file modification times as secondary signal
