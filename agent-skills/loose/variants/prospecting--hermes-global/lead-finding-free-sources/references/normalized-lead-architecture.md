# Normalized Lead Architecture (June 10, 2026)

## Schema
Three tables for tracking people, their multiple email addresses, and engagement events:

### `lead_scraper.people`
One UUID row per unique person. Schema:
- `id` UUID (uuid_generate_v4)
- `full_name` TEXT NOT NULL
- `city` TEXT DEFAULT ''
- `notes` TEXT DEFAULT ''
- `quality_score` INTEGER DEFAULT 30
- `status` TEXT DEFAULT 'new'
- `source` TEXT DEFAULT ''
- `created_at`, `updated_at` TIMESTAMPTZ

### `lead_scraper.emails`
One row per email address per person (FK to people.id):
- `email_type` — 'primary' or 'alt'
- `open_count`, `bounce_count` — auto-incremented by tracking pixel
- `quality_boost` — +5 per open, -10 per bounce
- `last_opened_at`, `last_bounced_at` — timestamps
- `verified` BOOLEAN

### `lead_scraper.email_events`
Individual tracking events (sent, opened, bounced, replied, clicked):
- `email_id` FK to emails.id
- `event_type` TEXT
- `event_data` JSONB (captures IP, user-agent, referrer)
- `created_at` TIMESTAMPTZ

## Quality Scoring
Each email gets `quality_boost` based on engagement:
- Open → +5 (person is reading)
- Click → +3 (person is interested)
- Bounce → -10 (email is dead)

If a person has 2+ emails, the one with opens gets quality raised; the dead one drops — eventually only the engaged email is used.

## Open Tracking Pixel
Public URL: `https://k11-alpha.tail957751.ts.net:8443/track/open/{email_uuid}`
Click tracker: `.../track/click/{email_uuid}?to=https://destination`

Powered by `scripts/email-tracker.py` (HTTP server on localhost:8089, exposed via Tailscale Funnel on port 8443).
