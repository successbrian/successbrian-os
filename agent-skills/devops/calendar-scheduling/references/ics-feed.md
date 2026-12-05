# ICS / iCal Feed (Google Calendar, Outlook, Apple, Thunderbird)

Read-only calendar subscription generated from `ecosystem_central.calendar.*` (canonical).

## Where

- Generator: `/home/successbrian/dashboard-api/calendar_ics.py` — pure function
  `build_ics(blocks, overrides, events, horizon_days=366, start_date=None)`.
- Endpoint: `GET /api/v1/calendar/ics` in `dashboard-api/main.py`.
- Published page (subscribe buttons + live week view):
  `https://granite-cedar-8zed.here.now/` (single-file HTML in `dashboard-api/calendar-page/`).
- JSON view: `GET /api/v1/calendar` (+ `?days=` up to 90, `?system=crew2|idemia`),
  `GET /api/v1/calendar/today`.

## Approach: concrete VEVENTs, no RRULE

Emit CONCRETE `VEVENT`s over a rolling horizon (default 366 days) instead of `RRULE`.
Simpler and more robust across Google/Outlook. Each event carries a STABLE UID so
subscriber re-fetches update in place instead of duplicating.

- UID format: `{system}-{YYYYMMDD}@calendar.altair` (deterministic per system+date).
- Include a `VTIMEZONE` block for `America/Chicago` (CDT/CST, US DST rules) so
  `TZID=America/Chicago` resolves. Normalize its internal line endings to CRLF.
- `METHOD:PUBLISH` (read-only), never `REQUEST`.
- ICS line endings are CRLF; final `END:VCALENDAR` + trailing CRLF.

## Rules / gotchas

- **Overnight shifts cross midnight:** when `end_time <= start_time` (Idemia
  17:30→02:00), set `DTEND` to the NEXT day. Otherwise you emit end-before-start.
- **Cancelled overrides → SKIP the event.** For a fresh subscribe, just omit it so
  the day shows free. (Do not emit `STATUS:CANCELLED` — clutters a new calendar.)
- **day_of_week mapping = 0=Sun..6=Sat** (Postgres `EXTRACT(dow)`), NOT Python's
  `isoweekday()` (1=Mon..7=Sun). Convert with `d.isoweekday() % 7`.
- Data model: `calendar.blocks` = weekly rhythm; `calendar.overrides` = per-date
  exceptions (cancel / reschedule); `calendar.events` = personal one-offs.

## Subscribe

- Google Calendar: Settings → Add calendar → From URL. Deep link:
  `https://calendar.google.com/calendar/r?cid=<encodeURIComponent(ICS_URL)>`
- Outlook: Add calendar → From internet. Deep link:
  `https://outlook.live.com/calendar/0/addfromweb?url=<encodeURIComponent(ICS_URL)>`
- Google subscribe-by-URL is READ-ONLY. True two-way Google needs the Calendar API
  (OAuth). Two-way for Apple/Thunderbird/Android/Nextcloud = self-hosted CalDAV
  (Radicale/Baikal) fed by `calendar.*`.

## Quick verification

```bash
curl -s https://<tunnel>/api/v1/calendar/ics | head
# expect: VCALENDAR -> VTIMEZONE -> VEVENT, content-type text/calendar
```

Structural checks: `BEGIN:VEVENT` count == `END:VEVENT` count; a cancelled-override
date is absent; an overnight shift's `DTEND` is +1 day from `DTSTART`.
