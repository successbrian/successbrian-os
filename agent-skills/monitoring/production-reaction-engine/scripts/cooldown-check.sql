-- Cooldown Check: Per-metric verification EXCLUDING DeepSeek broadcast false positives
-- Run against ecosystem_central database via psql:
--   psql -U successbrian -h localhost -p 5432 -d ecosystem_central -f cooldown-check.sql
-- Use this INSTEAD of naive should_escalate_to_brian() pattern matching when DeepSeek
-- DEPROVISIONED HARD STOP message exists in outbox (matches metric names in "Affects:" section).

SELECT
  pipeline_name,
  metric_name,
  COUNT(*) FILTER (
    WHERE created_at >= NOW() - INTERVAL '6 hours'
      AND message_text NOT LIKE '%DeepSeek%'
  ) AS recent_escalations,
  MAX(created_at) FILTER (
    WHERE created_at >= NOW() - INTERVAL '6 hours'
      AND message_text NOT LIKE '%DeepSeek%'
  ) AS latest_escalation,
  CASE
    WHEN COUNT(*) FILTER (
      WHERE created_at >= NOW() - INTERVAL '6 hours'
        AND message_text NOT LIKE '%DeepSeek%'
    ) > 0 THEN 'IN_COOLDOWN'
    ELSE 'EXPIRED'
  END AS cooldown_status
FROM successbrian_outbox
WHERE message_text LIKE '%PRODUCTION ALERT%'
  AND message_text ILIKE '%email_engagement%'
  AND message_text ILIKE '%revenue%'
  AND message_text ILIKE '%vera%'
  AND message_text ILIKE '%oliabo%'
  AND message_text ILIKE '%msv%'
GROUP BY pipeline_name, metric_name
ORDER BY pipeline_name, metric_name;
