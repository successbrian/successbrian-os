# Oliabo Email Infrastructure — Aug 31 2026

## Architecture Overview

```
outreach_sender.py + scripts in /tmp/send_*edina*.py
         ↓
    Gmail SMTP (oliabo.edina@gmail.com)
         ↓
    Plain emails (no tracking pixel, no wrapped links)
         ↓
    people_unified.email_tracking (send records)
         ↓
    SBOS tracking service :8090 ← receives open/click, but emails don't use it
         ↓
    ecosystem_central: email_recipients, link_click_events, outreach_sends, sbos_goals
```

## Key Components

### `outreach_sender.py` — `/home/successbrian/scripts/`
Core structured sender. Sends via Gmail SMTP, records to `outreach.queue`, fires SBOS tracking POST to `http://127.0.0.1:8090/api/send`.

```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
SMTP_USER=successbrian.vault@gmail.com
SMTP_PASS_FILE=/home/successbrian/.config/himalaya/vault_pass.txt
FROM_NAME=Brian
TRACKER_URL=http://127.0.0.1:8090
```

Campaign registry mapping (outreach.campaigns.id → SBOS outreach_campaign_registry.id):
```
1 → 3: TrafficStreemz
2 → 4: DrJerryZoom
3 → 1: OliaboEdina
```

### `tracking_service.py` — `/home/agents/workspace/tracking_service.py`
Python HTTP server on port 8090. Endpoints:
- `GET /o/{recipient_id}.gif` — open tracking pixel (1x1 transparent GIF)
- `GET /c/{recipient_id}?url=X` — click redirect + click event recording
- `POST /api/send` — record message sent (writes to `email_recipients` + `outreach_sends`)
- `POST /api/capture` — funnel lead capture

**Critical gap: outgoing emails are plain — no pixel, no wrapped links. tracking_service exists but receives nothing.**

### Ad-hoc send scripts — `/home/successbrian/tmp/send_*edina*.py`
Direct SMTP sends from `oliabo.edina@gmail.com` using app password `tmer ovbr sgai slom`. No tracking.

## Tracking Tables (ecosystem_central)

### `successbrian_os.outreach_campaign_registry` — ACTIVE
```
id | campaign_key   | campaign_name              | goal_id | target_daily_sends
1  | oliabo-edina   | Oliabo Edina MN Outreach   | 12      | 450
4  | drjerryzoom    | Dr. Jerry Zoom Outreach    | 20      | 900
3  | trafficstreemz | TrafficStreemz Affiliate   | 10      | 900
2  | gotbackup      | Got Backup Affiliate       | 11      | 50
```

### `successbrian_os.outreach_sends` — EMPTY (0 rows)
Sends should be written here but currently nothing is flowing in.

### `successbrian_os.sbos_goals` — Oliabo Edina state (Aug 31)
```
goal_name: Oliabo MLM to $5k/mo (id=12, slug=oliabo)
outreach_sent_total: 772
outreach_opens_total: 0        ← tracking not connected
outreach_confirmed_total: 6   ← manual RSVPs only
```

### `outreach_daily_metrics` — sparse, only campaign 1 has data
```
campaign_id=1 (oliabo-edina):
  2026-07-15: sends=766, opens=0, clicks=0, confirms=6
  2026-08-30: sends=2,   opens=0, clicks=0, confirms=0
```

## people_unified email tables

### `people.emails` — 7.8M rows, 869K total sends, 5 opens recorded
Key columns: `holehe_status`, `cadence_state`, `total_sends`, `total_opens`, `next_allowed_send`

### `people.email_tracking` — per-event log
event_types: `sent`, `opened`, `clicked`, `bounced`, `replied`

## SBOS Goals Integration

Goal IDs linked to campaigns:
- Goal 12 (oliabo) → campaign registry id 1 (oliabo-edina)
- Goal 20 (drjerryzoom) → campaign registry id 4 (drjerryzoom)

Tracking source: `successbrian_os.outreach_sent_total`, `outreach_opens_total`, `outreach_confirmed_total` on `sbos_goals`.

## The Gap

1. **No tracking pixels** — emails sent plain, opens invisible
2. **No link wrapping** — clicks invisible, can't measure engagement
3. **outreach_sends empty** — `track_sbos_send()` POSTs to :8090 but nothing writes to `outreach_sends`
4. **No time-zone windows** — sends fire whenever cron runs, not 6am–2pm local lead time
5. **No n8n orchestration** — scripts are ad-hoc, no centralized workflow management

## n8n Opportunity

n8n-fresno is available on k11-alpha with 2 active workflows. Natural role for n8n:
1. **Email orchestration**: Query `outreach.queue`, inject tracking, send via SMTP
2. **Webhook receiver**: Open/click events from `:8090` → update DB → advance funnel
3. **Daily metrics**: Roll up sends/opens/clicks → `outreach_daily_metrics`
4. **Event funnels**: Edina (bi-weekly) + DrJerryZoom (weekly) → `funnel_entries`
5. **SBOS goal events**: Write to `sbos_goals.outreach_*` columns on milestone events
