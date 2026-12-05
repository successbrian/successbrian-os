#!/bin/bash
# Scout lead inventory check — runs daily via no_agent cron at 7am
# Reports counts per city with source health breakdown.
# Uses ~/.pgpass for credentials.
# UPDATED 2026-06-11: removed email column (doesn't exist), added source breakdown + recency flag

psql -h 127.0.0.1 -p 5432 -U memory_writer -d ecosystem_central -t -A <<SQL
SELECT 
  COALESCE(city, 'unknown') AS city,
  COUNT(*) AS total,
  COUNT(*) FILTER (WHERE phone != '' AND phone IS NOT NULL) AS with_phone,
  COUNT(*) FILTER (WHERE quality_score > 0) AS scored,
  MAX(discovered_at::date) AS latest_lead,
  CASE 
    WHEN MAX(discovered_at) < NOW() - INTERVAL '48 hours' THEN 'STALE'
    ELSE 'OK'
  END AS recency
FROM lead_scraper.oliabo_leads
WHERE city IN ('edina','chicago','nashville','atlanta','duluth','mankato','rochester','worthington','sipology')
   OR city IS NULL OR city = ''
GROUP BY city
ORDER BY total DESC;
SQL

echo "---"
echo "=== SOURCE HEALTH (cities with self-feed drift) ==="

psql -h 127.0.0.1 -p 5432 -U memory_writer -d ecosystem_central -t -A <<SQL
SELECT
  city,
  COUNT(*) AS total_leads,
  COUNT(*) FILTER (WHERE source LIKE 'self-feed:%') AS self_feed,
  COUNT(*) FILTER (WHERE source NOT LIKE 'self-feed:%' AND source NOT LIKE '') AS strategy_leads,
  CASE
    WHEN COUNT(*) > 0 AND COUNT(*) FILTER (WHERE source LIKE 'self-feed:%') > COUNT(*) * 0.5 THEN 'WARN - mostly self-feed'
    WHEN COUNT(*) FILTER (WHERE source LIKE 'self-feed:%') = COUNT(*) AND COUNT(*) > 0 THEN 'ALERT - all self-feed, strategies dead'
    ELSE 'ok'
  END AS health
FROM lead_scraper.oliabo_leads
WHERE city IN ('edina','chicago','nashville','atlanta','duluth','mankato','rochester','worthington','sipology')
GROUP BY city
ORDER BY city;
SQL
