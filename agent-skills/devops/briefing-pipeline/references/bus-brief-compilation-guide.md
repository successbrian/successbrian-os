# Bus Brief Compilation Guide

Query patterns and data sources for the Wed/Thu 6:15am bus brief. Kept as a reference so future cron invocations don't rediscover schemas.

## Quick-Start: What to Gather

```
1. WEATHER → curl wttr.in
2. SCHEDULE → calendar.effective_day (user: altair)
3. DEALS → marketplace_listings (overnight Insane/Steal)
4. ISSUES → system_operations_log (errors/failures in last 24h)
5. LEADS → leads table (new in last 2 days)
6. SERVICES → systemctl is-active (dealsdesk-agent, a2a-hub, redis-bridge, pg-outbox-bridge)
```

## Weather (one curl)

```bash
curl -s "wttr.in/Fridley,Minnesota?format=%C+%t+%w+%h"
# Returns: Clear +58°F ↑6mph 84%
```

weather.com 404s for direct location URLs. NWS extraction behind SearXNG may fail. wttr.in is reliable, no API key, fast.

## Schedule

```sql
-- MUST use altair user. successbrian gets: permission denied for schema calendar
psql -h 127.0.0.1 -U altair -d altair -c "
  SELECT system, start_time, end_time, status, label 
  FROM calendar.effective_day 
  WHERE date = CURRENT_DATE 
  ORDER BY start_time;
"
```

## DealsDesk Overnight (Insane/Steal tier)

```sql
-- Count by tier from yesterday
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
  SELECT deal_tier, COUNT(*) 
  FROM marketplace_listings 
  WHERE created_at::date = CURRENT_DATE - INTERVAL '1 day' 
  GROUP BY deal_tier;
"

-- Top 5 Insane/Steal deals
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
  SELECT title, price, deal_tier, market_value, created_at 
  FROM marketplace_listings 
  WHERE created_at::date >= CURRENT_DATE - INTERVAL '1 day' 
    AND deal_tier IN ('Insane', 'Steal') 
  ORDER BY created_at DESC LIMIT 5;
"
```

## System Issues (last 24h)

```sql
-- Key columns: subsystem, action_type, status, error_message, timestamp
-- NOT: message, event_type
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
  SELECT subsystem, action_type, status, 
         LEFT(error_message, 120) as error_summary, 
         timestamp 
  FROM system_operations_log 
  WHERE timestamp >= CURRENT_DATE - INTERVAL '1 day' 
    AND status IN ('error', 'failure', 'critical') 
  ORDER BY timestamp DESC LIMIT 5;
"
```

## New Leads

```sql
-- Column is 'name' not 'first_name'/'last_name'
psql -h 127.0.0.1 -U successbrian -d ecosystem_central -c "
  SELECT name, source, status, created_at 
  FROM leads 
  WHERE created_at::date >= CURRENT_DATE - INTERVAL '2 days' 
  ORDER BY created_at DESC LIMIT 5;
"
```

## Service Health (one-liner)

```bash
systemctl is-active dealsdesk-agent.service a2a-hub.service redis-bridge.service pg-outbox-bridge.service 2>&1
# Note: dealsdesk-pipeline.service no longer exists — dealsdesk-agent.service is the active scanner
# Note: successbrian-svc.service is inactive/disabled — dealsdesk-agent has direct Telegram configured
# Note: anythingllm-server.service may be dead (since Jul 31) — SQLite fallback still works
```

## What NOT to Include

- System metrics (CPU, RAM, disk)
- Cron job statuses
- Routine ops noise
- Service health unless something is actually broken
- More than ONE question
- Markdown tables (unreadable on phone)

## Thursday-Specific: Funding Day

Thursdays Brian provides the DealsDesk weekly funding amount. If it hasn't been set this week, the bus brief question should ask for it. This gates all build budget calculations.

## Silent Fallback

If there's genuinely nothing new to report (no deals, no issues, no leads, no decisions needed), respond with exactly `[SILENT]` and nothing else. The cron delivery system will suppress the message.
