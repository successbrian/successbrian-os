# Ecosystem Central — Production Table Schemas

## production_alerts
Fires when a metric drops below/below threshold. Tracks firing → acknowledged → resolved lifecycle.

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| pipeline_name | text | e.g. `oliabo_leads`, `msv_pipeline` |
| metric_name | text | e.g. `leads_produced_hour` |
| current_value | numeric | Actual measured value |
| threshold_value | numeric | The trigger threshold |
| direction | text | `below` or `above` |
| severity | text | `critical`, `warning` |
| message | text | Human-readable alert text |
| suggested_action | text | Nullable |
| goal_id | integer | Nullable |
| triggered_at | timestamptz | When alert fired (default: now()) |
| acknowledged | boolean | Default false |
| acknowledged_at | timestamptz | Nullable |
| resolved | boolean | Default false |
| resolved_at | timestamptz | Nullable |

**Active alerts query:**
```sql
SELECT pipeline_name, metric_name, current_value, threshold_value, severity,
       CASE WHEN acknowledged THEN 'acknowledged' ELSE 'firing' END as status,
       triggered_at
FROM production_alerts
WHERE acknowledged = false AND resolved = false
ORDER BY triggered_at DESC;
```

## production_hourly
Hourly metric snapshots for all pipelines.

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| pipeline_name | text | Pipeline identifier |
| hour_bucket | timestamptz | Top of the hour |
| metric_name | text | Metric identifier |
| metric_value | numeric | Value recorded |
| metric_unit | text | Unit string |
| is_rate | boolean | Default false |
| goal_id | integer | Nullable |
| target_value | numeric | Target for this metric |
| on_track | boolean | Nullable |
| alert_triggered | boolean | Default false |
| alert_severity | text | Nullable |
| notes | text | Nullable |
| recorded_at | timestamptz | When record was written |

**Today's metrics by hour:**
```sql
SELECT hour_bucket, pipeline_name, metric_name, metric_value, alert_triggered
FROM production_hourly
WHERE recorded_at::date = '2026-09-02'
ORDER BY hour_bucket DESC, pipeline_name;
```

## production_targets
Active thresholds for all tracked metrics.

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| pipeline_name | text | Pipeline identifier |
| metric_name | text | Metric identifier |
| target_hourly | numeric | Hourly target |
| target_daily | numeric | Daily target |
| metric_unit | text | e.g. `count`, `dollars` |
| goal_id | integer | Nullable |
| warning_threshold | numeric | Fraction below target that triggers warning |
| critical_threshold | numeric | Fraction below target that triggers critical |
| is_active | boolean | Default true |
| created_at | timestamptz | |
| updated_at | timestamptz | |

**Active targets:**
```sql
SELECT pipeline_name, metric_name, target_hourly, target_daily
FROM production_targets
WHERE is_active = true
ORDER BY pipeline_name, metric_name;
```

## successbrian_outbox
Priority outbox for Telegram delivery. `priority=1` = escalation to Brian.

| Column | Type | Notes |
|--------|------|-------|
| id | bigint | PK |
| agent | text | Source agent (e.g. `altair`, `meghan-alpha`) |
| priority | integer | 1=escalation, 2=normal |
| message_text | text | Full message content |
| urls | text | Nullable |
| telegram_message_id | bigint | Nullable |
| telegram_chat_id | bigint | Nullable |
| created_at | timestamptz | |

**Recent escalations:**
```sql
SELECT agent, priority, LEFT(message_text, 300), created_at
FROM successbrian_outbox
WHERE agent = 'altair' AND priority = 1
AND created_at > NOW() - INTERVAL '24 hours'
ORDER BY created_at DESC;
```

## scraper_heartbeats
Scraper-level health tracking (NOT agent-level).

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| scraper_id | text | Unique scraper name |
| scraper_type | text | e.g. `msv`, `thatsthem` |
| status | text | Current status string |
| tasks_completed | integer | |
| blocks_hit | integer | Cloudflare blocks |
| last_task_at | timestamptz | Nullable |
| reported_at | timestamptz | Default now() |

**Active scrapers (last 2h):**
```sql
SELECT scraper_id, scraper_type, status, tasks_completed, blocks_hit, last_task_at
FROM scraper_heartbeats
WHERE reported_at > NOW() - INTERVAL '2 hours'
ORDER BY reported_at DESC;
```

## marketplace_listings
DealsDesk listings. Primary deal data store.

| Column | Type | Notes |
|--------|------|-------|
| id | integer | PK |
| source | text | `ebay`, `craigslist`, etc. |
| source_id | text | External listing ID |
| title | text | |
| price | numeric(10,2) | |
| status | text | `active` default |
| last_seen | timestamptz | Last time we scraped this |
| created_at | timestamptz | First time scraped |
| market_value | numeric(10,2) | AI-graded value |
| discount_pct | numeric(10,2) | % below market |
| deal_tier | text | `s-tier`, `a-tier`, etc. |
| flip_score | numeric(5,2) | |
| archived | boolean | Default false |
| archived_at | timestamptz | |

**Active listing stats:**
```sql
SELECT COUNT(*) as total_active,
       COUNT(*) FILTER (WHERE last_seen::date = CURRENT_DATE) as scraped_today,
       MAX(last_seen) as last_scraped
FROM marketplace_listings
WHERE archived = false;
```
