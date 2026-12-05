# Production-Based Monitoring (Aug 8, 2026)
# Brian's directive: measure "is it PRODUCING within 2 hours" not "is it running"

## The Principle

Every monitored component must answer: "Did it produce output in the last N minutes?" Not "Is the process alive?"

## The 4-Layer Detection Failure (from MSV scraper audit)

The MSV fleet had 19 processes. Only 4 were producing. Here's why 4 layers all failed:

| Layer | Check | Why It Failed |
|-------|-------|---------------|
| Systemd | Process alive? | Process WAS alive. Dead browser, but Python process running. |
| Throughput monitor | Tasks completed? | Measured WRONG TABLE. Reported 0/h but marked on_track=true. |
| Enrichment tracker | Cloudflare blocks? | Only checked 1 of 17 scrapers. 16 unmonitored. |
| NULL-result alerting | Abandoned records? | No query existed. 425K records stuck in NULL. |

## The Fix: Production Queries

Every 15 minutes, query ACTUAL OUTPUT:

```sql
-- MSV scrapers: are they enriching records?
SELECT COUNT(*) FROM people.people 
WHERE msv_date >= NOW() - INTERVAL '1 hour' AND msv_result IS NOT NULL;

-- Cron ticker: are jobs succeeding?
SELECT COUNT(*) FROM cron_jobs 
WHERE last_status = 'success' AND last_run_at > NOW() - INTERVAL '1 hour';

-- Enrichment: is the pipeline flowing?
SELECT COUNT(*) FROM people.tasks 
WHERE status IN ('completed','done') AND completed_at > NOW() - INTERVAL '15 minutes';

-- Gateways: are they processing messages?
SELECT COUNT(*) FROM huddle_messages WHERE created_at > NOW() - INTERVAL '1 hour';
```

## Alert Thresholds

| Metric | WARN | CRITICAL |
|--------|------|----------|
| Zero output in 1 hour | ⚠️ | 🔴 |
| Output below 50% of normal | ⚠️ | — |
| NULL-result rate > 10% | — | 🔴 |
| Dead browser errors > 20 in 5 min | — | 🔴 |

## Auto-Healer (30-Minute Cycle)

System crontab (independent of Hermes ticker):
```
*/30 * * * * /usr/bin/python3 /home/successbrian/scripts/auto_healer.py
```

Checks: cron ticker, gateway orphan count, MSV scraper count, disk %, swap, load, Lyra alive, PostgreSQL accepting. Auto-restarts what it can. Logs to altair.event_log.
