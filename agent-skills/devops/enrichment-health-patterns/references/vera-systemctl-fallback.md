# Vera Systemd Fallback Recovery

## When `systemctl restart vera_enricher.service` Fails with Timeout/Connection Errors

### Symptoms
- `systemctl stop vera_enricher.service` returns "Connection timed out"
- `systemctl start vera_enricher.service` returns "Failed to start: Connection timed out"
- Service remains inactive (dead) despite monitor detection of pending tasks

### Root Cause
In this environment, systemd can become unresponsive to stop/start commands while the underlying Python process continues running (or exits gracefully after queue exhaustion). The enrichment-service-monitor correctly detects the inactive-with-pending-tasks condition but cannot auto-recover via systemctl.

### Recovery Procedure

#### Step 1: Kill Any Stale Processes
```bash
# Find and kill any running vera_enricher.py processes outside systemd
ps aux | grep vera_enricher | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null
```

#### Step 2: Launch Script Manually
```bash
# Run the enrichment worker directly as the successbrian user
sudo -u successbrian /home/successbrian/.hermes/hermes-agent/venv/bin/python -u \
  /home/people_enricher/scrapers/vera/vera_enricher.py \
  --seed-limit 50 --batch 5 --max-queries 10 --sleep 60
```

#### Step 3: Verify Task Processing
```sql
-- Confirm pending vera_enrich tasks decreased
psql -d people_unified -c "SELECT COUNT(*) FROM people.tasks WHERE task_type = 'vera_enrich' AND status = 'pending';"
-- Should show count decreasing from previous value

-- Or check overall task status
psql -d people_unified -c "SELECT status, COUNT(*) FROM people.tasks WHERE task_type = 'vera_enrich' GROUP BY status;"
```

#### Step 4: Resume Monitoring
- The enrichment-service-monitor will continue its 5-minute cycle
- On the next cycle, it will detect the service as active (since the script is running)
- If systemd recovers, `systemctl restart` will work normally on subsequent cycles
- If systemd remains unresponsive, repeat the manual recovery procedure

### Escalation Trigger
If 2 consecutive monitor cycles (10 minutes total) detect the `inactive-with-pending-tasks` pattern with systemctl failures:
- Flag for infrastructure review of the K11-ALPHA systemd setup
- Consider whether to migrate to Pattern A (kill-safe restart) or Pattern B (llama-server-zombie fix) documented in `infrastructure-triage`

### Why This Matters
The monitor's detection logic is correct — it properly identifies when vera_enricher.service is inactive but pending vera_enrich tasks exist. The gap is in the recovery path: without a documented fallback, the monitor either escalates prematurely or silently fails. This support file closes the gap by providing a reliable manual recovery procedure that keeps the enrichment pipeline moving while the infrastructure issue is resolved.