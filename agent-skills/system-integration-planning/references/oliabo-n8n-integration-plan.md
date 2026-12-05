# Oliabo Email Outreach → n8n Integration Plan

**Date:** 2026-08-31
**Author:** Altair (after deep-dig with Brian)
**Status:** PROPOSAL — awaiting Brian's direction
**Workspaces:** Oliabo Campaign (#11) + Infrastructure & Nodes (#12)

---

## 1. Current State (verified 2026-08-31)

### Email sending — works
- **Sender account:** `oliabo.edina@gmail.com` via direct SMTP (port 587 STARTTLS)
- **App password:** stored in script at `/home/successbrian/tmp/send_*_*.py` (HARDCODED — security issue)
- **Active sender:** `/home/successbrian/scripts/outreach_sender.py`
  - Schema: `outreach.campaigns`, `outreach.queue`, `outreach.events`, `outreach.suppression`
  - Daily cap: 900 sends (warmup ramp from 50/day)
  - Throttle: 8s between sends
  - Writes to `successbrian_os.outreach_sends` via `track_sbos_send()` → `POST /api/send` on port 8090
- **Historical volume:** 869,316 total sends, 5 total opens recorded (tracking is broken)

### Tracking infrastructure — exists but disconnected
- **Open pixel:** `GET /o/{recipient_id}.gif` on port 8090 → updates `email_recipients.opened_at`
- **Click redirect:** `GET /c/{recipient_id}?url=X` on port 8090 → updates `email_recipients.clicked_at` + `link_click_events`
- **Send recording:** `POST /api/send` on port 8090 → inserts into `email_recipients` + `successbrian_os.outreach_sends`
- **Status:** code is deployed and listening, but **emails are sent plain** — no pixel, no wrapped links

### SBOS goal/funnel tables — exist, mostly empty
- `successbrian_os.sbos_goals` (11 rows; Oliabo Edina = goal_id 12, 772 sent / 0 opens / 6 confirms)
- `successbrian_os.outreach_campaign_registry` (4 rows; oliabo-edina, drjerryzoom, trafficstreemz, gotbackup)
- `successbrian_os.outreach_sends` — **0 rows** (writer exists but never fires correctly)
- `successbrian_os.outreach_daily_metrics` (6 rows; all 0 except one row showing 766 sends on 2026-07-15)
- `funnels`, `funnel_entries`, `funnel_steps` — schema ready, no Edina/Zoom funnels defined
- `event_stream` — schema ready for event registration/attendance

### n8n — restored, ready to deploy workflows
- Container: `n8n-fresno` on k11-alpha port 5678
- Encryption key + API key now persisted in compose
- Existing workflows: `CEO Brain — Actionable Intel Trigger`, `Fresno Funnel - FlexiFunnels to WhatsApp Opt-In`
- **Action needed:** delete `Fresno Funnel` workflow (no Fresno event exists)

### Cadence/validation
- `people.emails`: 7.8M rows, 869K sends, 5 opens
- `people.email_tracking`: 1.4M+ event rows
- `people.pipelines`: 14 active pipelines
- `people.invite_queue`: daily scheduling via `oliabo_daily_scheduler.py` (15-min cycle)
- Cadence states: `cold_42d`, `warm_weekly`, `hot_weekly`
- Holehe validation gates (`e.holehe_status = 'valid'`)
- **No time-of-day gating anywhere** — scripts send whenever they run

### Edina & DrJerryZoom specifics
- **Edina:** bi-weekly event, oliabo-edina@gmail.com
- **DrJerryZoom:** weekly event, no specific sender documented
- **No event-registration system** — relies on email replies

---

## 2. The Gaps

| Gap | Impact | Fix |
|---|---|---|
| No open pixel in outgoing emails | Can't measure engagement | Inject `<img src="http://k11:8090/o/{rid}.gif">` before send |
| No link wrapping | Can't measure clicks | Wrap every URL as `http://k11:8090/c/{rid}?url={encoded}` |
| No time-zone aware sending | Leads get emails at random hours | Check lead's state/country → only send 6am–2pm local |
| No n8n orchestration | Everything is cron-driven Python | Move daily flow to n8n scheduled workflows |
| No Edina/Zoom funnels in DB | Can't track progression | Create funnel definitions in `funnels` table |
| No event registration system | Manual reply tracking | Build RSVP webhook + attendance check-in |
| No goal auto-update | Daily metrics stale | n8n fires SBOS goal events on each event |
| Hardcoded app password | Security risk | Move to environment variable / secrets manager |

---

## 3. Proposed Architecture

### Layer 1: Tracker (already deployed, just connect)
- port 8090 service already handles open/click/send/capture
- Add: `/api/register` (event RSVP), `/api/attend` (event check-in), `/api/funnel-transition`

### Layer 2: Outreach_sender modifications
- Inject tracking pixel + link wrapping before send
- Resolve lead timezone from `people.people.state` (or `country`) → only send in 6am–2pm window
- Pull `recipient_id` from `email_recipients` insert (currently inserts post-send)
- Move app password to env var `OLIABO_GMAIL_APP_PASSWORD`

### Layer 3: n8n workflows (new)
- **WF1: Daily Send Orchestrator** — 06:00, 08:00, 10:00, 12:00 (per timezone bucket)
  - Query `outreach.queue` for due sends, filter by lead timezone
  - For each: wrap links, inject pixel, hand off to `outreach_sender.py` (or use n8n SMTP node)
  - Update `outreach_daily_metrics.sends`
- **WF2: Engagement Aggregator** — every 15 min
  - Read `email_recipients` for new opens/clicks since last run
  - Fire `event_stream` events
  - Update `outreach_daily_metrics.opens/clicks`
  - Advance `funnel_entries` for any Edina/Zoom leads
- **WF3: Event Registration Funnel** — webhook on `/api/register`
  - Receives RSVP from Edina/Zoom landing page
  - Inserts into `funnel_entries` for the event's funnel
  - Fires `event_stream` event with type=`rsvp_confirmed`
- **WF4: Daily Goal Roll-up** — 23:55 daily
  - Aggregate `outreach_daily_metrics` into `sbos_goals.outreach_sent_total`, `outreach_opens_total`, `outreach_confirmed_total`
  - Post velocity events
- **WF5: Weekly Optimizer** — Monday 06:00
  - Compute conversion rates per campaign
  - Suggest next-week send volume per pipeline

### Layer 4: Funnels (DB definitions)
- **Funnel: Oliabo Edina Bi-Weekly**
  - Steps: `invited → opened → clicked → rsvp → attended`
  - Source: `oliabo-edina` campaign
  - target_stream: `affiliate_sales`
- **Funnel: DrJerryZoom Weekly**
  - Steps: `invited → opened → clicked → registered → attended`
  - Source: `drjerryzoom` campaign
  - target_stream: `affiliate_sales`

### Layer 5: SBOS integration
- Every send, open, click, RSVP, attendance fires a `velocity_events` row
- Daily rollup updates goal counters
- Weekly optimizer exposes per-funnel KPIs to dashboard

---

## 4. Phased Roll-out

### Phase 1 — Connect the existing tracker (1 day)
- [ ] Modify `outreach_sender.py`: inject pixel + wrap links
- [ ] Move app password to env var
- [ ] Test: send 1 email, verify open + click recorded
- [ ] Result: 24h later, see real open/click rates

### Phase 2 — Add time-zone gating (0.5 day)
- [ ] Build lead-timezone lookup (state → tz, country → tz)
- [ ] Add send window filter to `outreach_sender.py`
- [ ] Test: queue a CA lead at 8am CT → only sends at 6am PT

### Phase 3 — Build n8n workflows (2 days)
- [ ] WF1 Daily Send Orchestrator
- [ ] WF2 Engagement Aggregator
- [ ] WF3 Event Registration Funnel
- [ ] WF4 Daily Goal Roll-up
- [ ] Delete Fresno Funnel workflow

### Phase 4 — Define Edina + Zoom funnels in DB (0.5 day)
- [ ] Insert into `funnels`, `funnel_steps`
- [ ] Wire landing pages to `/api/register` webhook

### Phase 5 — SBOS goal rollups (0.5 day)
- [ ] WF4 wired to update `sbos_goals`
- [ ] Weekly optimizer (WF5)

### Phase 6 — Multi-country support (1 day, when needed)
- [ ] Country → timezone map
- [ ] Country-specific send windows (not just US)

---

## 5. Open Questions for Brian

1. **Send window default:** is "6am–2pm" a hard rule, or do we have country overrides? (e.g. UK leads get 8am–4pm BST?)
2. **Tracking domain:** do we have a real DNS for the open pixel/click redirect, or are we using `http://k11:8090` directly? (k11 isn't routable from outside our tailnet)
3. **Event landing pages:** where do Edina/Zoom RSVPs come in? Do we have existing forms, or do we need to build them?
4. **Attendance check-in:** how do we know someone showed up? Zoom join log? Manual check-in? Some other signal?
5. **DrJerryZoom sender:** which Gmail account? Same `oliabo.edina@gmail.com` or a separate one?
6. **Existing email_recipients rows** (0 currently): do we start clean or backfill from the 869K historical sends?
7. **Gmail daily send limits:** 500/day for regular, 2000/day for Workspace. Are we hitting limits? Should we add a second account?

---

## 6. Risk Assessment

- **Gmail deliverability:** Sending 900/day from one account is risky. Recommend 200-300/day max per account.
- **Hardcoded password:** The current `tmer ovbr sgai slom` is a 2FA-bypass app password. Should be in env var or secrets manager NOW.
- **No unsubscribe handling:** Tracking service has no unsubscribe endpoint. Should add to be CAN-SPAM compliant.
- **Time zone edge cases:** DST changes will shift windows. Need tzdata-aware logic.
- **n8n single point of failure:** If n8n container dies, no sending. Need health check + alerting.

---

## 7. Decision Required

Brian — pick a path:

**A. Quick Connect (1 day):** Just inject tracking + add time-zone gating. No n8n. Get opens/clicks flowing.
**B. Full n8n Migration (5 days):** All 5 phases above. Edina + Zoom funnels in DB. Daily goal rollups.
**C. Hybrid (2-3 days):** Quick connect + Phases 3-4 (n8n workflows + funnel definitions). Skip Phase 5 for now.

---

## 8. Files Touched (per phase)

### Phase 1
- `/home/successbrian/scripts/outreach_sender.py` (modify)
- `/home/agents/workspace/tracking_service.py` (add unsubscribe endpoint)

### Phase 2
- `/home/successbrian/scripts/outreach_sender.py` (add tz filter)

### Phase 3
- n8n workflow JSONs (new)
- `/home/successbrian/scripts/oliabo_daily_scheduler.py` (potentially retire)

### Phase 4
- `funnels`, `funnel_steps` rows (insert)

### Phase 5
- SBOS velocity event integration

---

## 9. Verification Plan

After Phase 1:
```sql
SELECT count(*), count(opened_at), count(clicked_at)
FROM public.email_recipients WHERE created_at > NOW() - INTERVAL '24 hours';
```
Expect non-zero opens.

After Phase 3:
```sql
SELECT * FROM successbrian_os.outreach_daily_metrics
WHERE snapshot_date = CURRENT_DATE ORDER BY campaign_id;
```
Expect sends > 0, opens > 0, clicks > 0.

After Phase 4:
```sql
SELECT f.funnel_name, count(fe.id) as entries
FROM funnels f LEFT JOIN funnel_entries fe ON fe.funnel_id = f.id
GROUP BY f.funnel_name;
```
Expect Edina + DrJerryZoom funnels showing entries.

---

## 10. References

- n8n compose: `/home/successbrian/docker-compose-n8n.yml` (k11-alpha)
- n8n workflows: 3 active (CEO Brain, Fresno Funnel, MSV Queue)
- Tracker: `/home/agents/workspace/tracking_service.py` (port 8090, local)
- Sender: `/home/successbrian/scripts/outreach_sender.py`
- DBs: `ecosystem_central` (public schema, successbrian_os), `people_unified` (people schema)
- Goals: `successbrian_os.sbos_goals`
- Funnels: `public.funnels`, `public.funnel_steps`, `public.funnel_entries`
- Events: `public.event_stream`, `successbrian_os.velocity_events`