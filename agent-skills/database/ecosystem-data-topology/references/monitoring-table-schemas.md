# Monitoring Table Schemas (2026-09-17)

Session-specific reference for monitoring/pipeline table column shapes.
Verified against live DB on 2026-09-17 05:30 CDT.

## altair.monitoring_system_health (altair DB)
Columns: id, check_name, status, details (JSONB), checked_at
- details field contains structured JSON: streams, processes, revenue, etc.
- No system_name, value, threshold, or message columns.

## ecosystem_central.monitoring_system_health (ecosystem_central DB)
Columns: id, system_name, check_name, status, value, threshold, message, checked_at
- Separate schema from altair's version — DO NOT mix columns.

## ecosystem_central.production_hourly
Columns: id, pipeline_name, hour_bucket, metric_name, metric_value, metric_unit, is_rate, goal_id, target_value, on_track, alert_triggered, alert_severity, notes, recorded_at
- Column is `hour_bucket` NOT `hour_start`; timestamp is `recorded_at` NOT `created_at`.

## ecosystem_central.pipeline_throughput
Columns: id, snapshot_at, pipeline_name, pending_count, in_progress_count, daily_target, hourly_actual_last1h, on_track, notes, completed_today, cf_blocks_today, failed_today
- Timestamp: `snapshot_at` NOT `created_at`.

## ecosystem_central.pipeline_health
Columns: check_time, period, total_new_names, sources_active, sources_error, alert_triggered, alert_reason
- No `status` column — use `alert_triggered` and `sources_error` to assess.
- `check_time` (WITHOUT time zone) NOT `checked_at`.

## ecosystem_central.velocity_events
Columns: id, stream, event_type, entity_id, entity_type, timestamp, metadata (JSONB), revenue_usd, cost_usd, agent_source, created_at
- Has both `timestamp` and `created_at`; use `timestamp` for event time.
- Staleness as of 2026-09-17: 61 days (newest 2026-07-19, 25 total rows). Threshold <30 days CRITICAL EXCEEDED.

## Query patterns
Find stale monitoring: `SELECT check_name, status, checked_at FROM public.monitoring_system_health WHERE checked_at < NOW() - INTERVAL '30 minutes' ORDER BY checked_at DESC;`
Check velocity_events freshness: `SELECT MAX(timestamp), MIN(timestamp), COUNT(*) FROM public.velocity_events;`