# outreach_sender.py — Multi-Campaign Batch Email Sender (Aug 30, 2026)

## What It Is

Queue-based batch sender at `/home/successbrian/scripts/outreach_sender.py`. Pulls leads from `people_unified.people`, queues them, sends via SMTP with warmup ramp, records events.

## Schema

```
ecosystem_central.outreach.campaigns     — campaign definitions
ecosystem_central.outreach.queue        — per-lead send queue
ecosystem_central.outreach.events       — send/open/click/reply/bounce events
ecosystem_central.outreach.suppression  — suppression list (global)
```

Campaign schema: `id, name, subject, body_template, status, daily_limit, created_at`

Queue schema: `id, campaign_id, person_id, email, first_name, last_name, company, status (pending/sent/error), sent_at, message_id, error`

## Key Features

- **Warmup ramp**: starts at 50/day, +50/day up to campaign's `daily_limit`. State stored in `/home/successbrian/scripts/.outreach_warmup`
- **Daily cap enforcement**: `today_max_sends()` reads warmup state file, returns `min(daily_limit, ramp)`
- **Per-campaign**: `--campaign N` flag for multi-campaign targeting
- **Dry run**: `--dry-run` does everything except actually send (default mode)
- **Throttle**: `--throttle N` seconds between sends (default 8s)
- **SMTP**: uses `successbrian.vault@gmail.com` via himalaya credentials

## Commands

```bash
# Init schema (one-time)
python3 outreach_sender.py init

# Load next N leads into queue for campaign 1
python3 outreach_sender.py select --limit 900 --campaign 1

# Test run (no actual send)
python3 outreach_sender.py send --limit 900 --campaign 1 --dry-run

# Actually send
python3 outreach_sender.py send --limit 900 --campaign 1

# Check queue state
python3 outreach_sender.py stats --campaign 1

# Set warmup cap manually
python3 outreach_sender.py warmup 500
```

## Current State (Aug 30, 2026)

| Campaign | Name | Status | Queue | Daily Limit |
|----------|-------|--------|-------|-------------|
| 1 | TrafficStreemz reach-out | draft | 900 pending | 900 |
| 2 | (not created) | — | — | — |
| 3 | (not created) | — | — | — |

TrafficStreemz campaign is `draft` — must set `status='active'` before sends.

## How to Activate a Campaign

```sql
-- Set campaign active
UPDATE outreach.campaigns SET status='active' WHERE id=1;

-- Or insert new campaigns
INSERT INTO outreach.campaigns (name, subject, body_template, status, daily_limit)
VALUES ('My Campaign', 'Subject line {first_name}', 'Hi {first_name}, body here...', 'active', 900);
```

## CRITICAL GAP: No Cron Scheduled

`outreach_sender.py` has NO cron entry. It must be scheduled for each active campaign:

```bash
# Example: run at 8am daily for campaign 1
0 8 * * * /usr/bin/python3 /home/successbrian/scripts/outreach_sender.py send --limit 900 --campaign 1 >> /home/successbrian/logs/outreach_sender_c1.log 2>&1
```

**To set up a new campaign (e.g. drjerryzoom at 900/day):**

1. Insert campaign: `INSERT INTO outreach.campaigns (name, subject, body_template, status, daily_limit) VALUES ('Dr Jerry Zoom', 'Quick question', 'Hi {first_name}...', 'draft', 900);`
2. Load leads: `python3 outreach_sender.py select --limit 900 --campaign N`
3. Activate: `UPDATE outreach.campaigns SET status='active' WHERE id=N;`
4. Schedule cron: `0 8 * * * ... --campaign N`
5. Register in SBOS: `INSERT INTO successbrian_os.outreach_campaign_registry (campaign_key, campaign_name, goal_id, target_daily_sends) VALUES ('drjerryzoom', 'Dr Jerry Zoom', (SELECT id FROM successbrian_os.sbos_goals WHERE goal_name ILIKE '%jerry%'), 900);`

## Tracking Integration

`outreach_sender.py` does NOT call the tracking service (`http://127.0.0.1:8090`). It tracks via:
- `outreach.queue.status` = 'sent'
- `outreach.events.event_type` = 'sent'

To integrate with SBOS outreach tracking, the send loop should POST to tracking service after each send. Currently not wired.

## SMTP Credentials

Uses `successbrian.vault@gmail.com` via `/home/successbrian/.config/himalaya/vault_pass.txt`. Not `oliabo.edina@gmail.com`.

For oliabo-edina sends, the `edina-june25-send.py` script uses its own Gmail credentials (oliabo.edina@gmail.com).
