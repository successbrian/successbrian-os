# Outreach Tracking Architecture (Aug 30, 2026)

## Goal
Unified tracking for all affiliate/email campaigns across all agents (oliabo-edina, Meghan, Altair) visible in SBOS.

## Schema

### `successbrian_os.outreach_campaigns`
| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL | PK |
| campaign_key | TEXT UNIQUE | 'oliabo-edina', 'gotbackup', etc. |
| campaign_name | TEXT | Human name |
| goal_id | INTEGER FK | Links to SBOS goal |
| agent_id | TEXT | Primary sending agent |
| channel | TEXT | email/facebook/sms |
| affiliate_link | TEXT | |
| target_daily_sends | INTEGER | |
| target_confirmed_rate | NUMERIC | e.g. 0.005 = 0.5% |
| status | TEXT | active/paused/completed |

### `successbrian_os.outreach_metrics`
Daily snapshot per campaign. UNIQUE(campaign_id, snapshot_date).

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL | PK |
| campaign_id | INTEGER FK | |
| snapshot_date | DATE | |
| sent | INTEGER | |
| opened | INTEGER | From pixel |
| clicked | INTEGER | |
| replied | INTEGER | |
| bounced | INTEGER | |
| confirmed | INTEGER | RSVP/purchase |
| revenue | NUMERIC | |

### `successbrian_os.outreach_agents`
Which agents run which campaigns.

| Column | Type | Notes |
|--------|------|-------|
| id | SERIAL | PK |
| campaign_id | INTEGER FK | |
| agent_id | TEXT | 'oliabo-edina', 'altair', 'meghan-alpha' |
| agent_role | TEXT | sender/reviewer/manager |
| is_active | BOOLEAN | |

## Tracking Service API

Running at `http://127.0.0.1:8090` on K11 (PID 3460).

### Record a send
```
POST /api/send
Body: {"lead_id": 123, "agent_id": "oliabo-edina", "channel": "email",
       "email": "lead@email.com", "first_name": "Jane", "last_name": "Doe"}
Response: {"status": "sent", "recipient_id": 26, "lead_id": 123}
```
→ Inserts into `public.email_recipients` with status='sent', sent_at=NOW()

### Open pixel
```
GET /o/{recipient_id}.gif
```
→ Updates `public.email_recipients.opened_at`, increments `open_count`

### Click redirect
```
GET /c/{recipient_id}?url=https://affiliate-link.com
```
→ Updates `clicked_at`, `click_count`, inserts into `public.link_click_events`

## How to Add a New Campaign

1. Insert into `outreach_campaigns`:
```sql
INSERT INTO successbrian_os.outreach_campaigns
  (campaign_key, campaign_name, goal_id, agent_id, channel, target_daily_sends, target_confirmed_rate)
VALUES
  ('my-campaign', 'My Campaign Name',
   (SELECT id FROM successbrian_os.sbos_goals WHERE goal_name ILIKE '%my goal%'),
   'oliabo-edina', 'email', 100, 0.005);
```

2. Assign agents:
```sql
INSERT INTO successbrian_os.outreach_agents (campaign_id, agent_id, agent_role)
SELECT id, 'oliabo-edina', 'sender'
FROM successbrian_os.outreach_campaigns WHERE campaign_key = 'my-campaign';
```

3. Wire the send script to call tracking service:
```python
def track_send(lead_id, email, first_name, last_name=""):
    import urllib.request, json
    payload = json.dumps({
        "lead_id": int(lead_id),
        "agent_id": "my-campaign",
        "channel": "email",
        "email": email,
        "first_name": first_name,
        "last_name": last_name,
    }).encode()
    req = urllib.request.Request(
        "http://127.0.0.1:8090/api/send",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read())
```

4. Use open pixel in HTML emails:
```html
<img src="http://successbrian.com:8090/o/{recipient_id}.gif" width="1" height="1"/>
```

## Dashboard Views

### `successbrian_os.v_outreach_dashboard`
Per-campaign: total_sent, total_opened, total_confirmed, sent_7d, confirmed_7d, open_rate_pct, click_rate_pct, confirm_rate_pct, health_status (ACTIVE/UNDER_TARGET/STALLED/NOT_STARTED/PAUSED).

### `successbrian_os.v_sbos_dashboard`
Goals with outreach rollup: sent_7d, confirmed_7d, total_sent, total_confirmed per goal.

## Monitor Script
`/home/successbrian/scripts/sbos_outreach_monitor.py` — runs daily 8am, updates metrics from source tables, writes to `outreach_metrics`.
