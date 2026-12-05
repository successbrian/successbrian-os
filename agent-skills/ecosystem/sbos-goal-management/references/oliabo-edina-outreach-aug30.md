# Outreach Campaign System — Aug 30 Build

## What was built

Multi-campaign outreach tracking system for SBOS. All email campaigns write to
a unified schema in `successbrian_os`. Any agent can now send any campaign,
and all sends are tracked and visible in the SBOS dashboard.

## Two ID Systems

| System | Table | IDs | Used by |
|---|---|---|---|
| Send queue | `outreach.campaigns` | 1, 2, 3 | `outreach_sender.py` |
| SBOS registry | `successbrian_os.outreach_campaign_registry` | 1, 3, 4 | tracking service, dashboard |

Mapping (outreach.campaigns.id → registry.id):
- Campaign 1 = TrafficStreemz → registry id 3
- Campaign 2 = DrJerryZoom → registry id 4
- Campaign 3 = OliaboEdina → registry id 1

`outreach_sender.py` resolves this via `CAMPAIGN_REGISTRY_ID` dict + `_REGISTRY_CACHE`.

## Schema

### outreach.campaigns (send queue)
```sql
id serial PRIMARY KEY,
name text NOT NULL,
subject text, body_template text,
status text DEFAULT 'draft',  -- 'draft'=safe, 'active'=live
daily_limit int DEFAULT 900,
created_at timestamptz DEFAULT now()
```

### successbrian_os.outreach_campaign_registry (SBOS registry)
```sql
id SERIAL PRIMARY KEY,
campaign_key TEXT UNIQUE,  -- stable ID used as agent_id in API calls
campaign_name TEXT,
goal_id int FK→sbos_goals,
primary_agent text, channel text DEFAULT 'email',
from_email text, affiliate_link text,
target_daily_sends int DEFAULT 100,
target_open_rate float, target_click_rate float, target_confirm_rate float,
status text DEFAULT 'active', notes text,
created_at timestamptz DEFAULT now(), updated_at timestamptz DEFAULT now()
```

### successbrian_os.outreach_sends (per-send log)
```sql
id BIGSERIAL PRIMARY KEY,
campaign_id int FK→registry, lead_id BIGINT,
email text, first_name text, last_name text,
agent_id text, sent_at timestamptz DEFAULT now()
```
One row per send. Written by tracking service on every send.

### successbrian_os.outreach_daily_metrics (aggregated daily)
```sql
id SERIAL PRIMARY KEY,
campaign_id int FK→registry,
snapshot_date DATE UNIQUE,
sends int DEFAULT 0, opens int DEFAULT 0, clicks int DEFAULT 0,
replies int DEFAULT 0, bounces int DEFAULT 0, confirms int DEFAULT 0,
revenue numeric DEFAULT 0, created_at timestamptz DEFAULT now()
```
Aggregated daily. Written by `sbos_outreach_monitor.py`.

### successbrian_os.outreach_agents (agent assignments)
```sql
id SERIAL PRIMARY KEY,
campaign_id int FK→registry, agent_id TEXT,
agent_role TEXT,  -- sender | reviewer | manager
is_active boolean DEFAULT true
```

## outreach_sender.py

Location: `/home/successbrian/scripts/outreach_sender.py`

Commands:
- `outreach_sender.py init` — create outreach schema
- `outreach_sender.py select --limit 900 --campaign 1` — load next N leads into queue
- `outreach_sender.py send --limit 900 --campaign 1` — send (dry-run default)
- `outreach_sender.py send --limit 900 --campaign 1 --dry-run` — dry run
- `outreach_sender.py stats --campaign 1` — queue counts
- `outreach_sender.py warmup 50` — set warmup ramp start

SBOS tracking integration (after each successful send):
```python
track_sbos_send(campaign_id, person_id, email, first_name, last_name)
# Resolves outreach campaign id → (registry_id, campaign_key) via _REGISTRY_CACHE
# POSTs to http://127.0.0.1:8090/api/send
```

Leads source: `people.people` in `people_unified` (209M total, 524K with email).

## Tracking service (port 8090)

Location: `/home/agents/workspace/tracking_service.py`
Systemd: `oliabo-tracking.service`

Routes:
- `GET /o/{id}.gif` — open pixel, logs to `public.email_recipients`
- `GET /c/{id}?url=X` — click redirect, logs to `public.link_click_events`
- `POST /api/send` — records send to both tables; resolves agent_id→campaign_key→registry id

FK dropped Aug 30: `public.email_recipients.campaign_id` FK was pointing to
`public.email_campaigns` (wrong schema). Caused `ForeignKeyViolation` on every send.
Column still exists, no FK constraint.

## System cron — /etc/cron.d/sbos-outreach-campaigns

```
0 8  * * * root .../outreach_sender.py select --limit 900 --campaign 1
0 9  * * * root .../outreach_sender.py send   --limit 900 --campaign 1
0 9  * * * root .../outreach_sender.py select --limit 900 --campaign 2
0 10 * * * root .../outreach_sender.py send   --limit 900 --campaign 2
0 10 * * * root .../outreach_sender.py select --limit 450 --campaign 3
0 11 * * * root .../outreach_sender.py send   --limit 450 --campaign 3
```

All campaigns in DRAFT — nothing sends until: `UPDATE outreach.campaigns SET status='active' WHERE id=N`

## Dashboard query
```sql
SELECT campaign_key, health_status, total_sends, total_confirms,
       sends_7d, sends_yest, target_daily_sends
FROM successbrian_os.v_outreach_dashboard ORDER BY goal_id;
```
Health statuses: ON_TRACK | UNDER_TARGET | STALLED | AT_RISK

## Historical data
- oliabo-edina: 768 total sends (766 Jul 15 backfill + 2 test), 6 confirmed RSVPs
- trafficstreemz: 0 sends (queued, not active)
- drjerryzoom: 0 sends (registered, not active)
- gotbackup: 0 sends

## Known gaps
1. **Open/click tracking broken**: `successbrian.com:8090` not reachable from public internet.
   Pixel never loads for external email clients. Need public proxy or port.
2. **Confirm tracking**: Manual via `email_recipients.replied_at`. No automated path.
3. **Email content**: All campaigns use same generic body_template. No per-campaign customization.
