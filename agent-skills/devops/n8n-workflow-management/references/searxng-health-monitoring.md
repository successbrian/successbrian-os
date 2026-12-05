# SearXNG Health Monitoring & Failover

## search_engine_health Table
Tracks instance status, weight, response_time for weighted failover.

| Field | Purpose |
|-------|---------|
| instance_url | Full URL of SearXNG instance |
| instance_name | Human-readable name |
| instance_type | searxng/whoogle/4get |
| status | healthy/unhealthy |
| response_time | Seconds for /healthz |
| consecutive_failures | Auto-increment on failure |
| consecutive_successes | Auto-increment on success |
| weight | Priority: 10=self-hosted, 3=healthy public, 0=unhealthy |

## Current Cluster (Sep 14 2026)
| Instance | Weight | Status | Notes |
|----------|--------|--------|-------|
| http://search.node-echo:8080 | 10 | healthy | PRIMARY — self-hosted on Node Echo |
| https://searx.be | 3 | healthy | Public fallback |
| https://searx.tiekoetter.com | 3 | healthy | Public fallback |
| https://searx.lunar.icu | 3 | healthy | Public fallback |
| https://searx.oloke.xyz | 3 | healthy | Public fallback |
| 8 others | 0 | unhealthy | SSL/DNS/404 errors — auto-skipped |

## Auto-Recovery Logic
- 3 consecutive failures → status = 'unhealthy', weight = 0
- 3 consecutive successes → status = 'healthy', weight restored

## Health Check Cron
- `search-health-check.timer` — every 15 minutes
- Pings `/healthz` on all instances with weight > 0
- Updates table, promotes/demotes instances
- Logs errors

## Smart Search Function
```sql
smart_search(query, type, max_results, blocklist)
```
1. Tries instances in weight order (10 → 3 → 0)
2. Returns first successful result
3. If ALL fail → routes to Gemini Pro fallback
4. Logs attempt in `search_execution_log` with timing, errors, dids_score