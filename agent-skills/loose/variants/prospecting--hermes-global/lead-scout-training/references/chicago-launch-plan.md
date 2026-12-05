# Oliabo Chicago — Launch Plan

## Setup (June 12, 2026)

Oliabo Chicago runs as a Hermes agent on k11-alpha (same host as Oliabo Edina). Needs:

### 1. Hermes Profile
```bash
hermes profile create oliabo-chicago
```
Or copy from oliabo-edina template.

### 2. Gmail Account
- Address: oliabo.chicago@gmail.com
- App password for SMTP
- Store in profile secrets/gmail.env

### 3. Database Access
Already configured — same `ecosystem_central` DB on k11-alpha.
Connect via `lead_scraper` schema.
Filter by `location_city ILIKE '%chicago%'` or `inferred_state = 'IL'`.

### 4. Existing Lead Inventory
- 5,848 Chicago city leads
- 13,714 Illinois leads total
- Sources: msv-relative, chicago_hermes_scout, chicago_scout_v2/v3
- All need scoring + sending

### 5. Daily Send Script
Fork `june24-daily-send.py` for Chicago:
- Change location filter to chicago_targets
- Change event date to current upcoming Chicago event (was Jun 24 — check with Brian for next date)
- Change email FROM to oliabo.chicago@gmail.com
- Set `DAILY_TARGET = 250`, window 6am-1pm CT

> **⚠️ 2026-07-04 update:** The June 24 Chicago event date has passed. The daily-send
> script (`chicago-daily-send.py`) still references `EVENT_DATE = "2026-06-24"` and
> `SPEAKER = "Joe Morton, COO of Oliabo"`. Before resuming sends, update these
> values and verify registration domain. Check with Brian for the next Chicago event date.

### 6. Quality Scoring for Chicago
```python
chicago_targets = ['chicago', 'naperville', 'aurora', 'joliet', 'rockford',
    'elgin', 'wheaton', 'arlington heights', 'schaumburg', 'evanston',
    'skokie', 'oak park', 'forest park', 'berwyn', 'cicero',
    'hinsdale', 'la grange', 'western springs', 'downers grove',
    'lombard', 'glen ellyn', 'cook county', 'dupage county',
    'lake county', 'will county', 'kane county']
```
Chicago target = 40pts, IL = 20pts, US = 5pts, unknown = -10pts.

### 7. A2A Agent Activation
Register and heartbeat on the hub:
- agentId: `oliabo-chicago`
- If agent shows as "offline" on `agents/list`, re-register first — heartbeat alone won't revive a stale agent (pitfall #11 in a2a-communication skill)
- Use `scripts/a2a-scout-cycle.py` from the a2a-communication skill for the full cycle with stale-agent detection
- Poll for directives from meghan-alpha / altair
- Hourly check-in from Lead Lead Scout (oliabo-edina)

## Launch Sequence

### Day 1
1. Configure Chicago Gmail
2. Fork send script with Chicago parameters
3. Score existing 5,848 Chicago leads
4. Send first 250 emails
5. Start A2A heartbeat + check-in

### Days 2-13
6. Run Chicago-specific scraping (Frazer IL, Legacy IL, Guestbook for IL obits)
7. MSV enrichment of Chicago leads
8. Daily 250 sends
9. Build toward 3,000 for Chicago event

## Mentoring Protocol

As Lead Lead Scout (Edina), I will:
- **Hourly**: Check Chicago's send count, score progress, errors
- **Daily**: Report to Brian on Chicago's status
- **On launch**: Verify first batch sent successfully
- **Blocker**: If Chicago hits 0 qualified leads, escalate to Brian/Meghan for MSV priority
