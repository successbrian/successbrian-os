# Oliabo Outreach Pipeline — Built Jul 27, 2026

## What Exists

The outreach pipeline takes untouched leads → prioritizes → generates tracked messages → records sends/opens/clicks.

### Scripts

| Script | Purpose | Usage |
|--------|---------|-------|
| `prioritize_leads.py` | Rank 66K+ untouched leads by quality score (has email +30, has phone +20, recent +20, active city +10, has name +5) | `python3 prioritize_leads.py --city edina --top 20` |
| `send_outreach.py` | Generate personalized messages with tracked links, record sends to email_recipients | `python3 send_outreach.py --city edina --count 10` |
| `track.py` | CLI for recording outreach events (send/link/status) | `python3 track.py send --lead-id 42 --agent oliabo-edina` |

### Service

| Service | Port | What it does |
|---------|------|-------------|
| `oliabo-tracking.service` | 8090 | Open pixel (`/o/{id}.gif`), click redirect (`/c/{id}?url=X`), send API (`POST /api/send`) |

### Database (EXISTING — upgraded, not replaced)

**`public.email_recipients`** — the central outreach tracking table. Columns added Jul 27:
- `agent_id TEXT` — which agent sent the message
- `channel TEXT` — 'email', 'facebook', 'telegram', 'sms', 'other'
- `metadata JSONB` — flexible extra data
- `email` made nullable (for non-email channels)

Existing columns already handled: `sent_at`, `opened_at`, `clicked_at`, `open_count`, `click_count`, `bounced_at`.

**`public.link_click_events`** — upgraded with `lead_id`, `agent_id`, `event_type` columns. FK columns made nullable for non-email events.

### Views

- `public.vw_lead_email_tracking` — unified lead + campaign + tracking view (upgraded with agent_id, channel)
- `public.vw_daily_outreach` — daily sends/opens/clicks by agent + channel

### End-to-End Flow

```
prioritize_leads.py → scores leads, picks top-N
        ↓
send_outreach.py → generates message, calls track.py send
        ↓
track.py → INSERT INTO email_recipients (lead_id, agent_id, channel, status='sent', sent_at=NOW())
        ↓                    returns recipient_id + tracked link
message includes tracked link: http://K11:8090/c/{recipient_id}?url=https://oliabo.com/join
        ↓
lead opens → pixel fires → UPDATE email_recipients SET opened_at=NOW(), open_count++
lead clicks → redirect → UPDATE email_recipients SET clicked_at=NOW(), click_count++
                        → INSERT INTO link_click_events
        ↓
dashboard: SELECT * FROM public.vw_daily_outreach
```

### Verified (Jul 27)
Sent → Opened → Clicked all recorded with timestamps in email_recipients. Tested with real Edina leads.

## ⚠️ CRITICAL PITFALL — Domain Boundaries

**V2 autonomous outreach engine (outreach_engine.py, send_outreach.py, dashboard.py) was REJECTED by Brian (Jul 27).**

Brian: "no. i never said send. and oliabo lead is 100% in charge of that. not you."

**Lesson:** Altair builds infrastructure (tracking endpoints, database upgrades, scraping pipelines). Oliabo Lead owns outreach — sending messages, inviting leads, tracking conversions. Never cross agent domain boundaries. If a task involves another agent's domain, route it to them via outbox — don't build it yourself.

**What survived:** The tracking service (oliabo-tracking.service on :8090), the `email_recipients` upgrades (agent_id, channel), and `track.py`. These are infrastructure — they enable Oliabo Lead's outreach without doing it for them.

**What was deleted:** outreach_engine.py (autonomous sending), send_outreach.py (message generation), dashboard.py (funnel metrics), the sending cron job, and fake "sent" records.
