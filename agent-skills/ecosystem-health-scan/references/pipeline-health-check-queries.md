# Pipeline Health Check — Verified Queries & Column Layouts (Sep 16 2026)

Verified column names and ready-to-run queries for the ecosystem health check pattern. Column names were confirmed via `information_schema.columns` — do NOT guess.

## monitoring_system_health
| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK, auto-increment |
| system_name | text | e.g. 'pipeline_health_check', 'velocity_aggregator' |
| check_name | text | e.g. 'comprehensive_health_check_20260916_0642' |
| status | text | 'critical', 'warning', 'ok' |
| value | text | Summary value (often truncated) |
| threshold | text | Expected threshold |
| message | text | Full detail (may be very long) |
| checked_at | timestamp with time zone | Auto-defaults to now() |

### Stale entry check (>30 minutes)
```sql
SELECT COUNT(*) FROM monitoring_system_health
WHERE checked_at < NOW() - INTERVAL '30 minutes';
```

### Latest comprehensive health check
```sql
SELECT * FROM monitoring_system_health
WHERE check_name LIKE 'comprehensive_health%'
ORDER BY checked_at DESC LIMIT 3;
```

## production_hourly
| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| pipeline_name | text | e.g. 'oliabo_leads', 'oliabo_signups' |
| hour_bucket | timestamp with time zone | NOT `hour` |
| metric_name | text | e.g. 'leads_produced_hour', 'revenue_hour' |
| metric_value | numeric | |
| metric_unit | text | 'count', 'signups', 'usd', etc. |
| is_rate | boolean | true for per-hour metrics |
| goal_id | integer | |
| target_value | numeric | |
| on_track | boolean | |
| alert_triggered | boolean | |
| alert_severity | text | 'critical' |
| notes | text | JSON status breakdown |
| recorded_at | timestamp with time zone | |

### Latest production metrics
```sql
SELECT pipeline_name, metric_name, metric_value, metric_unit, on_track, alert_triggered, alert_severity
FROM production_hourly
WHERE hour_bucket = (SELECT MAX(hour_bucket) FROM production_hourly)
ORDER BY pipeline_name, metric_name;
```

### Critical alerts in last N hours
```sql
SELECT COUNT(*) FROM production_hourly
WHERE hour_bucket >= NOW() - INTERVAL '2 hours'
AND alert_triggered = true;
```

## pipeline_throughput
| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| snapshot_at | timestamp with time zone | NOT `checked_at` |
| pipeline_name | text | e.g. 'msv_enrich', 'msv_lookup' |
| pending_count | bigint | |
| in_progress_count | bigint | 0 = STALLED |
| daily_target | bigint | Usually 30000 |
| hourly_actual_last1h | bigint | Throughput rate |
| on_track | boolean | |
| notes | text | e.g. 'CF: 688/705' |
| completed_today | bigint | |
| cf_blocks_today | bigint | Cloudflare blocks |
| failed_today | bigint | |

### Stalled pipeline check
```sql
SELECT pipeline_name, pending_count, in_progress_count, on_track, hourly_actual_last1h, daily_target,
       CASE WHEN in_progress_count = 0 THEN 'STALLED'
            WHEN hourly_actual_last1h < daily_target/24 THEN 'UNDERPERFORMING'
            ELSE 'OK' END AS status
FROM pipeline_throughput
WHERE snapshot_at = (SELECT MAX(snapshot_at) FROM pipeline_throughput);
```

## pipeline_health
| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| check_time | timestamp without time zone | NOT `checked_at` |
| period | text | 'hourly', 'daily' |
| total_new_names | integer | |
| sources_active | integer | Usually 65 |
| sources_error | integer | >0 = error |
| alert_triggered | boolean | |
| alert_reason | text | |

### Cron stall detection
```sql
SELECT MAX(check_time) as last_run FROM pipeline_health;
-- If > 1 day ago, cron is stalled
```

## velocity_events
| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| stream | text | affiliate, content, real_estate, training |
| event_type | text | lead, conversion, click, etc. |
| entity_id | text | |
| entity_type | text | post, conversion, click |
| timestamp | timestamp without time zone | Event time |
| metadata | text | JSON |
| revenue_usd | numeric | |
| cost_usd | numeric | |
| agent_source | text | |
| created_at | timestamp with time zone | Row insert time |

### Freshness check
```sql
SELECT stream, event_type, COUNT(*) as cnt, MAX(timestamp) as latest
FROM velocity_events
GROUP BY stream, event_type
ORDER BY stream, event_type;

-- Days since last event:
SELECT EXTRACT(EPOCH FROM (NOW() - MAX(timestamp)))/86400 as days_since_last
FROM velocity_events;
```

## velocity_aggregator.py connection fix
If script fails with "trust authentication failed":
```bash
export PGHOST=localhost PGPORT=5432 PGUSER=successbrian PGPASSWORD='Mem0ry_Wr1t3!2026'
python3 /home/successbrian/velocity_aggregator.py --daily
```
PgBouncer (port 6432) does NOT allow postgres user — use successbrian on 5432 instead.
