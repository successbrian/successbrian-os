# Calendar Integration Architecture (designed Aug 24, 2026)

The calendar (`ecosystem_central.calendar.*`) is becoming the *availability brain* for the whole
operation. Three integration layers were designed this session.

## 1. ICS feed → Google Calendar / Outlook (BUILT)

- `GET /api/v1/calendar/ics` serves an RFC 5545 feed.
- Concrete VEVENTs over a 366-day rolling horizon (no RRULE), stable UIDs
  (`{system}-{YYYYMMDD}@calendar.altair`) so subscriber re-fetches update in place.
- `VTIMEZONE` for America/Chicago included (DST-correct).
- **Cancelled overrides are SKIPPED** (no event), not emitted as `STATUS:CANCELLED`.
- **Overnight shifts** (`end_time <= start_time`, e.g. Idemia 17:30→02:00) roll the end date +1 day.
- Subscribe: Google Calendar → Settings → Add calendar → From URL; Outlook → Add → From internet.
- Public URL is a Cloudflare quick tunnel — **EPHEMERAL**, rotates on restart. Railway = permanent.

## 2. Booking tools + CRM → calendar (appointments write path — PLANNED)

- `POST /api/v1/calendar/appointments` + `calendar.appointments` table.
- Every booking source POSTs `{date, time, prospect, notes}` → lands in calendar → ICS → everywhere.
- **ContactFlowCRM is Brian's OWN vibe-coded SaaS** (network-marketing CRM, "analytics brain").
  Integration is first-party: add one write call to his code, no OAuth/third-party battle.
- **TidyCal** = AppSumo's own scheduling tool (acquired 2022). Connects to Google/Outlook for
  availability; native integrations are Zapier + Zoom + ICS. Brian does **NOT** use Zapier or Zoom —
  he vibe-codes his own webhook straight at the appointments endpoint.
- Availability routing: TidyCal reads busy/free from the connected Google Calendar (which is
  subscribed to our ICS) → only offers real free slots. Real-time upgrade = `/api/v1/availability`.

## 3. Quiet-hours ping queue (PLANNED)

- Every agent ping carries `{message, priority: normal|high|emergency}`.
- Delivery worker checks the live calendar; mid-Crew-2 non-emergency pings are HELD and flushed
  as one batch at shift end. Emergency delivers immediately.
- Proposed emergency set (Brian to confirm): gateway down, DB broken, A2A hub unreachable,
  revenue-critical failure. Everything else waits until shift end.

## Webinar funnel — LiveWebinar vs Adilo

- **LiveWebinar** = webinar-first: evergreen/automated webinars as a core feature, on-demand,
  real API, deep email/CRM integrations (AWeber, GetResponse, Brevo, ConvertKit, ActiveCampaign,
  HubSpot, Infusionsoft, Klaviyo, Drip, Constant Contact...).
- **Adilo** = video-hosting-first: ad-free hosting, "Video Channels" (Netflix-style), on-demand
  webinars as one use case, monetization (PayPal/Patreon/Ko-Fi).
- Recommendation: **LiveWebinar** for the automated-webinar→conversion funnel; Adilo later if a
  permanent video library is wanted.
- Post-webinar CTA exits: (a) schedule → TidyCal → appointments endpoint; (b) email →
  ContactFlowCRM + provider; (c) WhatsApp → **GAP** (no infra; needs WhatsApp Business API — phase 2).

## Canonical facts / constraints

- ContactFlowCRM does NOT send email natively; it integrates with AWeber/GetResponse/Systeme.io/
  SendGrid/Mailgun via API/OAuth and only tracks opens/clicks/conversions.
- No Zapier, no Zoom anywhere in Brian's stack — integrations are vibe-coded first-party calls.
