# Two-Layer Pipeline Health Checking Pattern

## Discovery
Date: 2026-09-06
Context: During routine ecosystem health check, discovered that all enrichment processes appeared healthy (running) but data pipelines were severely stalled.

## The Problem
Traditional health checking only verifies Layer 1 (process health):
- Are gateway/daemon processes running? 
- Do services respond to heartbeat checks?

This misses Layer 2 failures where:
- Processes run but are stuck in error loops
- Data ingestion pipelines are blocked
- Database writes fail silently
- Throughput drops to zero despite active processes

## The Pattern
Always check **both layers** when assessing pipeline health:

### Layer 1: Process/Scheduler Health
- Are gateway processes running? (check `ps aux`, systemd status)
- Are cron jobs executing on schedule? (check `last_run_at` in pipeline_health)
- Do services send heartbeat signals? (check monitoring tables)
- Are there recent logs indicating activity?

### Layer 2: Data Flow/Throughput Health
- Is data actually moving through the pipeline?
- Check table update timestamps (are they advancing?)
- Check throughput metrics (records_in/out, rate_per_min)
- Check event streams for recent activity
- Check for backlog accumulation (pending counts)

## Key Tables to Check
For SuccessBrianOS ecosystem:

**Layer 1 Checks:**
- `system_operations_log` - recent activity and errors
- `altair.system_health_checks` - service health status
- `public.agentic_systems` - agent last_seen timestamps
- Process tables (if they exist)

**Layer 2 Checks:**
- `pipeline_throughput` - snapshot_at timestamp, pending/in_progress counts
- `velocity_events` - timestamp of latest events
- `production_hourly` - hour_bucket of latest records
- `tasks` or pipeline-specific tables - updated_at timestamps
- `pipeline_health` - last_run_at, error_message

## Detection Query Template
```sql
-- Layer 1: Process Health
SELECT 
  'process_health' as check_type,
  COUNT(*) as total_checks,
  SUM(CASE WHEN status IN ('healthy', 'OK', 'COMPLETED') THEN 1 ELSE 0 END) as healthy_count
FROM altair.system_health_checks
WHERE created_at > NOW() - INTERVAL '1 hour';

-- Layer 2: Data Flow Health  
SELECT 
  'data_flow_health' as check_type,
  MIN(CASE WHEN table_name = 'pipeline_throughput' THEN 
        EXTRACT(EPOCH FROM (NOW() - last_update)) END) as pipeline_staleness_sec,
  MIN(CASE WHEN table_name = 'velocity_events' THEN 
        EXTRACT(EPOCH FROM (NOW() - last_update)) END) as velocity_staleness_sec,
  MIN(CASE WHEN table_name = 'production_hourly' THEN 
        EXTRACT(EPOCH FROM (NOW() - last_update)) END) as hourly_staleness_sec
FROM (
  SELECT 'pipeline_throughput' as table_name, MAX(snapshot_at) as last_update FROM pipeline_throughput
  UNION ALL
  SELECT 'velocity_events' as table_name, MAX(timestamp) as last_update FROM velocity_events
  UNION ALL
  SELECT 'production_hourly' as table_name, MAX(hour_bucket) as last_update FROM production_hourly
) t;
```

## Alerting Criteria
Trigger alerts when:
- Layer 1 fails: No healthy processes in last check interval
- Layer 2 fails: Any critical table stale > threshold (e.g., 30min for real-time, 4h for hourly)
- Both layers fail: Critical immediate attention required

## Example Failure Cases from 2026-09-06
- **Process Health (Layer 1)**: PASSED - vera_enricher and thatsthem scrapers running
- **Data Flow Health (Layer 2)**: FAILED - 
  - pipeline_throughput: 55 days stale
  - velocity_events: 58 days stale  
  - production_hourly: empty last 2 hours
  - Root cause: MSV scrapers in critical state (28/28 unhealthy)

## Implementation Notes
1. Always layer your health checks - never rely on just process uptime
2. Create composite health scores that factor in both layers
3. When Layer 1 passes but Layer 2 fails, investigate:
   - Error loops in workers
   - Database connection issues
   - Queue backlogs or processing blocks
   - Silent exceptions in data pipelines
4. Document the specific failure mode in your health check details for faster triage