# Enrichment Service Monitor DeepSeek Hard Stop Validation - September 5, 2026

## Session Context
Validation of enrichment-service-monitor behavior during confirmed DeepSeek API hard stop (negative balance) on September 5, 2026.

## Key Findings

### 1. vera_enricher Service Behavior During Hard Stop
- **Service state**: vera_enricher.service - inactive (not running)
- **Root cause**: Service exited gracefully after processing all available tasks (0 pending vera_enrich tasks)
- **Contributing factor**: DeepSeek balance NEGATIVE (−$0.35) - hard stop prevents API authentication
- **Expected behavior**: Service correctly inactive when queue empty, regardless of DeepSeek status

### 2. Monitor Response Validation
- **enrichment-service-monitor check**: Correctly identified vera_enricher as inactive but with 0 pending tasks
- **Decision**: Did NOT attempt restart (correctly classified as "idle by design")
- **Validation**: This confirms the monitor's logic properly distinguishes:
  - Genuinely stuck service (active but not processing despite pending tasks) → restart warranted
  - Idle service (inactive with 0 pending tasks) → no action needed
  - Service with work queued but not processing → restart may be warranted (but ineffective during DeepSeek hard stop)

### 3. Metric Behavior During Hard Stop
- **vera_enricher.vera_throughput**: 0.0 (critical alert firing)
- **Interpretation**: Expected during DeepSeek hard stop
  - If service were running: would encounter HTTP 402 errors, process 0 tasks/hour
  - If service inactive (as observed): 0 tasks/hour because not running
- **Key insight**: During DeepSeek hard stop, vera_enricher.vera_throughput = 0.0 does NOT indicate service failure requiring restart

### 4. Other Enrichment Service Health
All other enrichment services confirmed healthy during validation:
- enrichment-monolith.service: active, running
- msv-worker@1-3: active, running  
- verified-msv-scraper@1-8: active, running
- msv-scraper@1-20: active, running
- msv-firefox@1-8: active, running

### 5. Monitor Execution Details
- **Script**: enrichment_service_monitor.py --once
- **Execution time**: ~5.4 seconds
- **Restarts triggered**: 0
- **Task query timeouts**: 0 observed (Sep 5 fix for partial index utilization active)
- **Log confirmation**: No "Could not check task queue for vera_enricher.service: canceling statement due to statement timeout" warnings

## Correct Response Procedure During DeepSeek Hard Stop

When observing vera_enricher.vera_throughput = 0.0 alert:

1. **Verify service state and queue depth**:
   ```bash
   # Check service status
   systemctl is-active vera_enricher.service
   
   # Check pending vera tasks (the key decision factor)
   sudo -u successbrian psql -d people_unified -c "
     SELECT COUNT(*) 
     FROM people.tasks 
     WHERE task_type='vera_enrich' 
       AND status='pending' 
       AND (assigned_to IS NULL OR assigned_to='') 
       AND (worker_id IS NULL OR worker_id='')
   "
   ```

2. **Interpret results**:
   - If service inactive AND pending tasks = 0 → **Correct idle state** (no action needed)
   - If service inactive AND pending tasks > 0 → **Genuinely stuck** (attempt restart, but will be ineffective until DeepSeek resolved)
   - If service active AND pending tasks > 0 AND throughput = 0 → **Investigate DeepSeek connectivity** (do not restart - ineffective until balance positive)

3. **DeepSeek balance verification** (required before any action):
   - Check for DeepSeek balance alerts in outbox
   - Confirm negative balance requires manual top-up at platform.deepseek.com/account
   - **Do not** attempt service restart as remedy for DeepSeek hard stop

## Why Restarting Doesn't Resolve DeepSeek Hard Stop

1. **If service is running**: Restarting only reloads the same process with unchanged (empty) API credentials
2. **If service is inactive**: Starting it creates a process that will immediately encounter HTTP 402 errors
3. **Outcome**: Zero useful work performed regardless of restart attempt
4. **Only effective remedy**: Manual DeepSeek account top-up to restore positive balance

## Related Knowledge

- See `vera-deepseek-hard-stop-guidance.md` (production-reaction-engine) for general DeepSeek hard stop procedures
- See `deepseek-negative-balance-hard-stop.md` for DeepSeek balance context
- Service exhaustion patterns: covers expected behavior when work queues are empty
- Refer to enrichment-service-monitor skill for full monitoring logic and auto-restart thresholds

## Validation Commands

To reproduce this hard stop validation scenario:

```bash
# 1. Check vera_enricher service and queue status (key decision point)
echo "=== vera_enricher service state ==="
systemctl is-active vera_enricher.service
echo "=== Pending vera_enrich tasks (decision factor) ==="
sudo -u successbrian psql -d people_unified -c "SELECT COUNT(*) FROM people.tasks WHERE task_type='vera_enrich' AND status='pending' AND (assigned_to IS NULL OR assigned_to='') AND (worker_id IS NULL OR worker_id='');"

# 2. Verify other enrichment services health
echo "=== Other enrichment services ==="
systemctl list-units --type=service --all | grep -E '(enrichment-monolith|msv-worker|msv-scraper|msv-firefox|verified-msv)' | head -10

# 3. Run enrichment service monitor validation
echo "=== Running enrichment service monitor ==="
python3 /home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py --once

# 4. Check for expected vera_enricher alerts (should be firing during hard stop)
echo "=== Recent vera_enricher alerts ==="
sudo -u successbrian psql -d ecosystem_central -c "SELECT triggered_at, metric_name, current_value FROM production_alerts WHERE pipeline_name='vera_enricher' AND triggered_at > NOW() - INTERVAL '2 hours' ORDER BY triggered_at DESC LIMIT 5;"
```