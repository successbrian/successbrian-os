# Rural Freeze Prep — Full Operational Spec
**Status:** Planning (Project 1748, Goal 1596 — "Rural Mountain West")  
**Updated:** 2026-08-30

---

## What It Is

Two-sided marketplace + dispatch network for emergency plumbing in rural MT/ID/WY and expansion territories. Customer books at RuralFreezePrep.com/book — fully self-serve, zero human needed for routine bookings. Route optimization assigns specific appointment times.

**Revenue model:** Survey/lead capture → education/nurture → water heater pre-order → Brian earns $150/job dispatch fee from plumber + unit commission.

---

## Plumber Tiers

### Standard — $150/appointment
Brian provides: booking platform, SMS dispatch, payment processing, n8n automation.  
Plumber handles: own phone, schedule, customer service.

### Premium — $497/mo + $150/appointment
Brian provides EVERYTHING in Standard, PLUS:
- Live answering service (staff answers plumber's business line 24/7)
- Proactive lead generation (Brian drives leads to plumber's territory)
- Schedule management (staff books appointments, manages calendar)
- Customer service for plumber's business
- CRM management, job history, re-engagement
- Days on/off management, emergency availability windows
- Route optimization (jobs clustered geographically)
- Discounted slot creation ("$100 off tomorrow 2pm")

**Coverage maintenance:** 20-min response requirement. 2 missed dispatches = backup dispatched. 7 days silence = exclusivity revoked.

---

## Lead Attribution Pricing

- **Brian-generated lead** (RuralFreezePrep.com, SEO, Google Ads): $150 dispatch fee
- **Plumber-generated lead** (plumber's own URL, e.g. mikesplumbing.com/book?ref=mikesplumbing): $75 dispatch fee

Plumber's custom booking URL: `https://ruralfreezeprep.com/book?ref=[plumber_slug]&zip=[zip]`

---

## Referral Bounty System

| Tier | Who | Reward | Trigger |
|---|---|---|---|
| Customer-to-customer | Any homeowner | $25/job | Completed job |
| Organization | Farm Bureau, Co-op, HOA, Chamber | $25/job | Completed job |
| Pastor | Church pastor | $25/job | Completed job; can donate to church benevolence fund |

Pastors are the key network: each referral chain also opens Got Backup and Oliabo affiliate opportunities.

---

## Route Optimization

When daily slots fill, system optimizes job order geographically (OSRM or self-hosted Valhalla on K11). Each customer receives a specific appointment time based on optimized route position. SMS sent to all customers with their exact time. Plumber receives a run sheet PDF.

**Technical:** OSRM running on K11 Alpha, n8n calls HTTP Request node, Python nearest-neighbor heuristic for optimization.

---

## Twilio AI Routing

Brian's Twilio is the central nervous system for all SMS, phone, WhatsApp across all businesses.

**Numbers (one per use case — Brian owns Twilio, pays ~$36/mo):**
- (307) 555-0101 → RuralFreezePrep (customers + plumbers)
- (307) 555-0102 → Got Backup
- (307) 555-0103 → Oliabo
- (307) 555-0104 → Brian personal + TidyCal

Brian's Twilio is the backbone for all SMS/voice across every business. Hiro.fm also routes through Twilio for outbound voice.

**Personal AI lane:** Brian texts (307) 555-0104 → Twilio webhook → n8n → A2A hub → Altair/Lyra → responds → Twilio outbound. Brian has his entire AI team in his pocket.

**Hiro.fm:** Voice cloning outbound calls — call leg runs through Brian's Twilio.

---

## Booking

**TidyCal** (lifetime AppSumo deal, $49 paid) — Brian's personal calendar for pastor/org meetings.

**Availability:**
- Sunday: 8am, 9am, 10am
- Monday: 9pm
- Tuesday: 9pm
- Wednesday: TBD (Brian's full relationship day)
- Thursday: 9pm
- Friday: 9:30pm

Staff pre-qualifies prospects, schedules in TidyCal. Brian shows up prepared. Wednesdays are the high-touch sales day.

---

## Staff Model

1-2 office staff funded entirely by Premium plumber retainers ($497/mo each).  
**Staff NOT for:** dispatch coordination (automated).  
**Staff FOR:** onboarding plumbers, escalations, quality control, Got Backup sales calls, pastor/org relationship setup.

Staff KPIs: dispatch metrics + Got Backup signups/week + pastor partnerships/month + Oliabo campaign recruits.

---

## The Pastor/Org Strategy

Pastors are the grassroots distribution channel. The plumber dispatch builds trust. Staff uses that trust to pitch Got Backup and Oliabo. Brian closes pastor relationships on Wednesdays.

Every satisfied customer = potential referral. Every referral = potential Got Backup signup. Every pastor = affiliate for all three businesses.

**Three-business referral chain per pastor:**
1. Rural Freeze Prep dispatch ($25/job bounty)
2. Got Backup membership (affiliate commission)
3. Oliabo campaign partnership (per-campaign fee + commission)

---

## Stack

| Tool | Purpose | Paid |
|---|---|---|
| Twilio | SMS, WhatsApp, phone, Hiro.fm voice | Brian's account |
| TidyCal | Brian's booking calendar | Lifetime ($49 AppSumo) |
| Systeme.io | Email, funnels, landing pages, Got Backup/Oliabo | Monthly |
| FlexiFunnels | [integration TBD] | TBD |
| Hiro.fm | Voice cloning outbound | Subscription |
| n8n (VPS) | Workflow automation | VPS cost |
| Postgres (K11) | Jobs, routing, customer data | K11 |
| A2A Hub | AI agent orchestration | — |

---

## Related SBOS Records

- Goal 1596: "Rural Mountain West" (active)
- Project 1748: "Rural Freeze Prep — Plumber Dispatch Network" (planning)
- 13 tasks in `ecosystem_central.tasks` linked to project 1748
- `rural_freeze_prep_jobs` table on K11 (25 columns, 4 indexes)
- n8n workflows: `rural-freeze-prep-dispatch-v3.json`, `rural-freeze-prep-twilio-inbound.json`
