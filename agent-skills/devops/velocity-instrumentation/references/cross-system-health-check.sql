-- Cross-System Health Check (Sep 16, 2026 — velocity-instrumentation skill)
-- Run when velocity_events is found stale. Correlates 3 tables + processes
-- to distinguish single-stream gap from systemic infrastructure failure.
-- Connection: psql -h 127.0.0.1 -p 5432 -U successbrian -d ecosystem_central

-- 1. Velocity events freshness (all 5 streams)
SELECT 
  stream,
  MAX(timestamp) as last_event,
  NOW() - MAX(timestamp) as staleness
FROM velocity_events
GROUP BY stream
ORDER BY staleness DESC;

-- 2. Monitoring system health staleness
SELECT 
  COUNT(*) as stale_entries,
  MIN(checked_at) as oldest_check
FROM monitoring_system_health
WHERE checked_at < NOW() - INTERVAL '30min';

-- 3. Pipeline health cron status
SELECT 
  MAX(check_time) as last_cron_run,
  NOW() - MAX(check_time) as cron_staleness,
  SUM(sources_error) as persistent_errors
FROM pipeline_health;

-- 4. Pipeline throughput stalls
SELECT 
  pipeline_name,
  pending_count,
  in_progress_count,
  hourly_actual_last1h,
  daily_target,
  CASE WHEN in_progress_count = 0 AND pending_count > 100000 THEN 'STALLED'
       ELSE 'ACTIVE' END as status
FROM pipeline_throughput
ORDER BY snapshot_at DESC;

-- 5. Process supervision check (terminal, not SQL):
-- systemctl is-active vera-enricher thatsthem-scraper thatsthem-slow
-- ps aux | grep -E "(vera_enricher|thatsthem)" | grep -v grep
