# Email Tracking & Followup Pipeline

## Overview

A lightweight email tracking system that logs opens, clicks, and bounces via tracking pixels and redirect URLs. The data flows into PostgreSQL for scoring and automated followup.

## Architecture

```
Email sent with tracking pixel → Recipient opens email
  → HTTP request to tracking server (port 8089)
    → INSERT INTO lead_scraper.email_events (email_id, event_type, event_data)
    → UPDATE lead_scraper.emails (open_count++, last_opened_at, quality_boost += 5)

Email sent with tracking link → Recipient clicks link
  → HTTP redirect through tracking server
    → INSERT INTO lead_scraper.email_events (email_id, event_type='clicked', event_data={url})
    → UPDATE lead_scraper.emails (quality_boost += 3)

Bounce → Same event tracking pattern
  → UPDATE lead_scraper.emails (bounce_count++, quality_boost -= 10)
```

## Database Schema

### lead_scraper.email_events
```sql
id          uuid PRIMARY KEY DEFAULT uuid_generate_v4()
email_id    uuid NOT NULL FK → lead_scraper.emails(id)
event_type  text NOT NULL       -- 'opened' | 'clicked' | 'bounced' | 'replied'
event_data  jsonb DEFAULT '{}'  -- {url: "..."} for clicks, {reason: "..."} for bounces
created_at  timestamptz DEFAULT now()

Indexes: btree(email_id), btree(event_type)
```

### lead_scraper.emails (relevant columns)
```sql
id               uuid PK
email            text
person_id        uuid FK → lead_scraper.people(id)
quality_boost    integer DEFAULT 0     -- auto-updated by tracker
open_count       integer DEFAULT 0     -- auto-incremented
last_opened_at   timestamptz           -- auto-updated
bounce_count     integer DEFAULT 0     -- auto-incremented
last_bounced_at  timestamptz
```

## Tracking Server

The `email-tracker.py` script runs a lightweight HTTP server on port 8089:

- `GET /track/open/{email_id}` — 1x1 transparent pixel response, logs the open event
- `GET /track/click/{email_id}?url={encoded_url}` — 302 redirect to the actual URL, logs the click event

Both handlers auto-update `quality_boost` on the emails table.

**Auto-scoring logic:**
| Event | quality_boost change |
|-------|---------------------|
| Opened | +5 |
| Clicked | +3 |
| Bounced | -10 |
| 3+ bounces | Flag for list cleanup |

## Oliabo Followup Agent

The `oliabo-followup` Hermes profile runs every 15 min and watches the email_events table for new activity:

### Each Cycle
1. Query events from the last 15 minutes:
   ```sql
   SELECT ee.event_type, ee.created_at, e.email, p.full_name, e.quality_boost
   FROM lead_scraper.email_events ee
   JOIN lead_scraper.emails e ON ee.email_id = e.id
   JOIN lead_scraper.people p ON e.person_id = p.id
   WHERE ee.created_at > NOW() - INTERVAL '15 minutes'
   ORDER BY ee.event_type, ee.created_at DESC;
   ```
2. Score by quality_boost:
   - **50+** = HOT (clicked links, multiple opens) — flag for priority contact
   - **20-49** = WARM (consistent opens) — nurture with automated sequence
   - **5-19** = COOL (occasional opens) — keep on standard rotation
   - **< 5** = COLD — drop after 5 sends with no engagement
3. Update lead status in oliabo_leads: `status = 'hot' / 'warm' / 'cool'`
4. Report daily stats. Never alert Edina directly.

## Scoring & Segmentation

The `quality_boost` field accumulates behavioral data over time:

| Score | Label | Action |
|-------|-------|--------|
| 50+ | HOT | Flag for priority. These clicked a link = self-identified interest. |
| 20-49 | WARM | Consistent opens. Enter automated followup sequence. |
| 5-19 | COOL | Occasional interest. Stay on standard drip. |
| < 5 | COLD | No engagement after 3+ sends. Drop from active. |

## Followup Agent Design Principles

- **Edina invites. Followup converts.** The invite agent (Edina) gets butts in chairs. The followup agent works the behavioral data to turn opens into attendees.
- **No alerts to the human.** The followup agent operates silently — scoring, segmenting, nurturing. Only reports aggregate stats daily.
- **Behavior over time.** One open is noise. Two opens is interest. A click is intent. The quality_boost captures this trajectory.
- **Automated sequences for warm leads.** Consistent openers get a different message stream than cold leads. Never send the same email to everyone.

## Setup Requirements

1. `email-tracker.py` running on port 8089 (HTTP server)
2. `oliabo-followup` Hermes profile with cron cycle every 15 min
3. Emails must include tracking pixel: `<img src="http://{host}:8089/track/open/{email_id}" width="1" height="1">`
4. Links should go through tracker: `http://{host}:8089/track/click/{email_id}?url={actual_url}`
5. Gateway watchdog covering the oliabo-followup profile
