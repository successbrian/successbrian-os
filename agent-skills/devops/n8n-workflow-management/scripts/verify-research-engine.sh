#!/bin/bash
# Verify Research Engine Deployment

echo "=== SearXNG Search Cluster ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT instance_name, weight, status, response_time, consecutive_failures
FROM search_engine_health
ORDER BY weight DESC;"

echo ""
echo "=== Research Functions ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT proname FROM pg_proc WHERE proname IN (
  'smart_search','execute_deep_research','research_content_pipeline',
  'cron_deep_research_daily','handle_research_request'
);"

echo ""
echo "=== Research Goals (Initiative 15) ==="
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
SELECT id, title, priority, status FROM public.goals
WHERE initiative_id = 15 AND title ILIKE '%search%' OR title ILIKE '%research%' OR title ILIKE '%deep%' OR title ILIKE '%SearXNG%'
ORDER BY id;"

echo ""
echo "=== Systemd Timers ==="
systemctl list-timers | grep -E 'research|search' || echo "No timers found"