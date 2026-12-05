# Oliabo City Stall Diagnostic

Query to identify which Oliabo-scouted cities have stopped producing leads. Run during any deep-dive health check.

## Primary Query — Stalled Cities (≥20 total, 0 in last 24h, ≥3 days since last)

```sql
WITH city_stats AS (
  SELECT 
    UPPER(TRIM(location_city)) as city_norm,
    COUNT(*) as total,
    MAX(created_at) as last_added,
    COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '7 days') as last_7d,
    COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '24 hours') as last_24h
  FROM lead_scraper.oliabo_leads
  GROUP BY UPPER(TRIM(location_city))
  HAVING COUNT(*) >= 20
)
SELECT city_norm, total, last_7d, last_24h, 
  ROUND(EXTRACT(EPOCH FROM (NOW() - last_added))/3600)::int as hours_since_last
FROM city_stats
WHERE last_24h = 0 
  AND last_added < NOW() - INTERVAL '3 days'
ORDER BY total DESC;
```

## Activity Status Summary (≥100 total)

```sql
WITH city_stats AS (
  SELECT 
    UPPER(TRIM(location_city)) as city_norm,
    COUNT(*) as total,
    COUNT(*) FILTER (WHERE created_at > NOW() - INTERVAL '24 hours') as last_24h
  FROM lead_scraper.oliabo_leads
  GROUP BY UPPER(TRIM(location_city))
  HAVING COUNT(*) >= 100
)
SELECT city_norm, total, last_24h,
  CASE WHEN last_24h > 100 THEN 'HOT' 
       WHEN last_24h > 10 THEN 'ACTIVE' 
       WHEN last_24h > 0 THEN 'TRICKLE' 
       ELSE 'STALLED' END as status
FROM city_stats
ORDER BY total DESC;
```

## Interpretation

- **HOT (>100/24h):** Gateway working, pipeline healthy — Edina is the canonical example (2,956/24h as of Aug 8)
- **ACTIVE (10-100/24h):** Working but modest — Chicago (56/24h)
- **TRICKLE (1-9/24h):** Gateway may be running but pipeline nearly dry
- **STALLED (0/24h, >3 days):** Gateway running but NOT producing. Check:
  1. Is the SearXNG pipeline feeding new queries to this city's gateway?
  2. Is the city saturated? (Brian: "Fresno had 55%+ of metro population named — we likely won't find more via SearXNG")
  3. Is the gateway actually scraping or just alive? Check `pipeline.searxng_query_queue` for that city's agent_id

## Cross-Reference with SearXNG Queue

```sql
SELECT agent_id, status, COUNT(*), MAX(created_at)
FROM pipeline.searxng_query_queue
GROUP BY agent_id, status
ORDER BY COUNT(*) DESC;
```

If a city's agent_id has no pending queries, the pipeline isn't feeding it — that's why it stalled.

## Saturation Check

Some cities stall because the pipeline EXHAUSTED available leads, not because it broke. Fresno (479 leads, 308h stalled as of Aug 8) was previously identified as 55%+ saturated. Before diagnosing a stall as a failure, check whether the city simply has no more discoverable leads via SearXNG.
