-- MSV Critical Check: Run BEFORE --fix-msv
-- Confirms MSV is in confirmed critical state (alert_triggered=true, sev=critical).
-- Do NOT run --fix-msv when MSV is at warning level (self-healing within tolerance).
--
-- Usage: psql -h /var/run/postgresql -U successbrian -d ecosystem_central -f msv-critical-check.sql

SELECT
  pipeline_name,
  metric_name,
  metric_value,
  alert_triggered,
  alert_severity,
  CASE
    WHEN alert_triggered = true AND alert_severity = 'critical' THEN 'CRITICAL — proceed with --fix-msv'
    WHEN alert_triggered = true AND alert_severity = 'warning' THEN 'WARNING — evaluate, do NOT auto-fix'
    ELSE 'OK — skip --fix-msv'
  END AS action
FROM production_hourly
WHERE hour_bucket = (SELECT max(hour_bucket) FROM production_hourly)
  AND metric_name LIKE '%msv%'
ORDER BY metric_name;