# Pipeline Health Check Execution Pattern — Sep 6 2026

## Trigger
End-of-session or cron-based pipeline health check. Run when the ecosystem
needs a comprehensive status snapshot across velocity, enrichment, and
process health.

## Database
All queries target `ecosystem_central` unless noted otherwise.

## The 9-Check Procedure

### 1. Velocity Aggregator Refresh
```bash
python3 /home/successbrian/velocity_aggregator.py --daily 2>&1
```
Expect 5 streams (affiliate, content, marketplace, real_estate, training).
If all show 0 events → revenue pipeline stalled.

### 2. monitoring_system_health — Stale Detection
```sql
SELECT system_name, check_name, status, checked_at, NOW() - checked_at AS staleness
FROM monitoring_system_health
WHERE NOW() - checked_at > INTERVAL '30 minutes'
ORDER BY checked_at ASC;
```
> Threshold: entries older than 30 minutes are stale. In Sep 2026 sessions,
> ALL entries were stale (last update 1h54+ min ago).

### 3. production_hourly — Recent Data Check
```sql
SELECT pipeline_name, metric_name, metric_value, recorded_at,
       alert_triggered, alert_severity
FROM production_hourly
WHERE recorded_at > NOW() - INTERVAL '4 hours'
  AND alert_triggered = true
ORDER BY pipeline_name, recorded_at DESC;
```
Key metrics to watch:
- `msv_pipeline.msv_enrich_throughput` (target: high, often 65K/d target)
- `vera_enricher.vera_throughput` (target: 100/hr)
- `email_engagement.email_engagement_hour` (target: 5/hr)
- `oliabo_leads.leads_with_email_hour` (target: 40/hr)
- `revenue.revenue_hour` (target: varies, track against velocity)

### 4. pipeline_throughput — Stall Detection
```sql
-- Current state — look for growing pending + not on_track
SELECT pipeline_name, snapshot_at, pending_count, in_progress_count,
       on_track, NOW() - snapshot_at AS staleness
FROM pipeline_throughput
WHERE on_track = false OR NOW() - snapshot_at > INTERVAL '30 minutes'
ORDER BY snapshot_at DESC
LIMIT 10;

-- Trend analysis — compare pending counts over last 3 hours
SELECT pipeline_name, snapshot_at, pending_count, completed_today
FROM pipeline_throughput
WHERE snapshot_at > NOW() - INTERVAL '3 hours'
ORDER BY pipeline_name, snapshot_at DESC;
```
> Staleness threshold: pending growing + 0 completed = pipeline stalled.
> Historical entries from July 12-13 can be 54-56 days stale.

### 5. pipeline_health — Cron Job Errors
```sql
SELECT check_time, period, total_new_names, sources_active, sources_error,
       alert_triggered, alert_reason
FROM pipeline_health
ORDER BY check_time DESC LIMIT 20;

-- Active alerts
SELECT check_time, period, sources_error, alert_reason
FROM pipeline_health
WHERE alert_triggered = true
ORDER BY check_time DESC LIMIT 10;
```
Cross-reference with `monitoring_system_health` for ERROR_STATUS cron jobs.

### 6. Process Checks
```bash
# vera_enricher — should be running, check CPU usage
ps aux | grep vera_enricher | grep -v grep

# thatsthem-scraper — count running processes
pgrep -fla 'thatsthem'

# Any zombie/defunct processes
ps aux | grep -E 'Z|defunct' | grep -v grep
```

### 7. velocity_events — Staleness Check
```sql
SELECT stream, MAX(timestamp) AS last_event,
       NOW() - MAX(timestamp) AS staleness,
       COUNT(*) AS total_events
FROM velocity_events
GROUP BY stream
ORDER BY last_event ASC;
```
> CRITICAL threshold: >30 days stale. In Sep 6 session, ALL streams were
> 49-60 days stale (last event July 11, 2026). 25 total events across 4
> streams.

### 8. Log Results to monitoring_system_health
Insert fresh entries with current timestamp:
```sql
INSERT INTO monitoring_system_health
(system_name, check_name, status, value, threshold, message, checked_at)
VALUES
  ('pipeline_health_check', 'velocity_aggregator_daily', 'warning',
   '0 events across 5 streams', '>=1 event/stream',
   '<detailed message>', NOW()),
  ... (repeat for each check)
;
```
> Always clear stale entries or insert fresh ones — the table self-reports
> staleness and all old entries should be considered stale if >30min.

### 9. A2A Escalation to meghan-alpha
Two channels:
1. **knowledge_bridge table** (primary, DB-level):
```sql
INSERT INTO altair.knowledge_bridge
(sender, target, subject, body, urgency, created_at)
VALUES ('altair', 'meghan-alpha', '<subject>', '<body>',
        'critical', NOW());
```

2. **A2A hub message/send** (real-time, JSON-RPC):
```python
import json, urllib.request
hub = "http://127.0.0.1:18087/"  # local hub
# Fallback: "http://100.118.196.66:18087/" (Node Zero)
body = {
    "jsonrpc": "2.0",
    "method": "message/send",
    "params": {
        "from": "altair",
        "to": "meghan-alpha",
        "type": "health_alert",
        "message": "<detailed message>",
        "priority": "high"
    },
    "id": 1
}
req = urllib.request.Request(hub, data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=8) as resp:
    result = json.loads(resp.read().decode())
    # Success: {"sent": true, "message_id": "...", "to": "meghan-alpha",
    #            "delivery": "queue"}
```

> **A2A Hub Discovery (Sep 6 2026):** The local hub at 127.0.0.1:18087 is
> reachable but has 0 agents registered. Node Zero (100.118.196.66:18087)
> is the authoritative registry. The `message/send` method accepts both:
> - Simple format: `{"from":"...", "to":"...", "type":"...", "message":"...",
>   "priority":"..."}`
> - A2A-standard format: `{"from":"...", "to":"...", "message":{...},
>   "msg_type":"..."}`
> The simple format is preferred for quick escalations — it returns
> `sent: true, delivery: "queue"` immediately.
> **Pitfall:** Using `sender` instead of `from` causes silent failure.
> **Pitfall:** Using `tasks/send` method name instead of `message/send`
> returns `-32601 Method not found`.
