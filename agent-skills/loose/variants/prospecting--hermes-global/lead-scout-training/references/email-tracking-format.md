# Email Tracking Format

## URL Structure
All tracking pixels use:
```
http://successbrianvps.com:7777/{city}?open={MMDD}{email_id}
```
- `{city}` — campaign (`edina`, `chicago`, `nashville`, `atlanta`)
- `{MMDD}` — 4-digit event date (e.g., `0624` for June 24)
- `{email_id}` — `lead_emails.id` integer (PK of the email record)

Example: `http://successbrianvps.com:7777/edina?open=0624423`

## Why This Format
- Clean — no raw email addresses in URLs (no privacy leak)
- Campaign-taggable — path identifies the city
- Date-taggable — MMDD prefix identifies the event
- Short — fits in email HTML without wrapping

## How It Works
1. Send script looks up `lead_emails.id` for recipient
2. Generates URL with `{MMDD}{email_id}`
3. URL embedded as 1x1 GIF pixel in HTML
4. On open, email client loads pixel → tracker logs to `email_events`

## Tracker Infrastructure
| Property | Value |
|----------|-------|
| Host | node zero (srv1485029, 100.118.196.66) |
| Domain | successbrianvps.com |
| Port | 7070 |
| Service | email-tracker.service (systemd, auto-restart) |

## Querying Opens
```sql
-- Opens by campaign
SELECT COUNT(*) FROM lead_scraper.email_events 
WHERE event_type = 'opened' AND event_data->>'city' = 'edina';

-- Opens by event date
SELECT COUNT(*) FROM lead_scraper.email_events 
WHERE event_type = 'opened' AND event_data->>'token' LIKE '0624%';

-- Specific openers (for followup targeting)
SELECT DISTINCT l.full_name, l.email
FROM lead_scraper.email_events ev
JOIN lead_scraper.lead_emails e ON ev.email_id::text = e.id::text
JOIN lead_scraper.oliabo_leads l ON e.lead_id = l.id
WHERE ev.event_type = 'opened' AND ev.event_data->>'token' LIKE '0624%';
```

## Postmortem (June 11, 2026)
First 298 emails: broken tracking (wrong port, wrong machine, wrong format). Zero opens recorded. All fixed for future sends.

## Re-Invite Logic
- Opens 2+ emails → moved up quality queue
- Opens after event date → still interested, worth followup
- Never opens → deprioritized

See `references/followup-protocol.md` for day-after retargeting sequence.
