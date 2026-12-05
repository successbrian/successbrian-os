# TrafficStreemz Funnel Architecture — 90-Day Trial System

## Overview
Complete architecture for the TrafficStreemz $30/mo membership system with 90-day free trial triggered by joining GottaHaveTraffic ($25/mo) + GotBackup ($9.97/mo).

## The Offer: "Get TrafficStreemz Free for 90 Days"

### Entry Requirements (Member Pays Directly)
| Service | Cost | Purpose |
|---------|------|---------|
| **GottaHaveTraffic** | $25/mo (Single) / $125/mo (Quint) | 250-1,250 clicks/mo to member's funnel |
| **GotBackup** | $9.97/mo | 6TB cloud backup + **built-in email system** |

**TrafficStreemz Trial**: $0 for 90 days (normally $30/mo)

### Trial Inclusions (90 Days Free)
- ✅ 2x monthly crypto/forex investing webinars (live)
- ✅ Webinar recordings archive (searchable)
- ✅ Personal lead capture page (`trafficstreemz.com/u/{username}`)
- ✅ ContactFlowCRM access (pipeline, analytics, video summarization)
- ✅ 25 video summarizations/month (upload → searchable report)
- ✅ 2x monthly Zoom calls (community, hot seats, Q&A)
- ✅ Analytics dashboard (traffic → opt-in → recruit conversion)
- ✅ Member directory, badge, leaderboard ("Club" identity)

### Trial → Paid Conversion
- **Auto-convert** at Day 90 → $30/mo subscription
- **Downgrade path**: Keep GHT + GotBackup, lose TrafficStreemz access
- **Upgrade path**: Add Systeme.io ($27-97/mo) for pro funnels/email

## The 7 Psychological Hooks (Loss Aversion > Gain Framing)

| # | Hook | What They Build | What They Lose | Conversion Trigger |
|---|------|-----------------|----------------|-------------------|
| 1 | **Lead Capture Page** | 47+ leads, personal funnel | Page → 404, leads orphaned | "Keep your digital real estate" |
| 2 | **CRM Pipeline** | 23 contacts staged, follow-up rhythm | Pipeline frozen, momentum dead | "Don't lose your rhythm" |
| 3 | **Video Summaries** | 18 searchable reports (second brain) | Library locked, no new processing | "Your knowledge base. Built for you." |
| 4 | **Analytics Dashboard** | Conversion rates, traffic ROI, source truth | Read-only, no new optimization | "Stop guessing. Keep knowing." |
| 5 | **2x Monthly Zoom** | Tribe, accountability, live Q&A | Kicked from calls, no replays | "Your tribe meets twice a month" |
| 6 | **Webinar Recordings** | 12 sessions archived, searchable | Recordings locked | "Market moves fast. Keep the edge." |
| 7 | **Club Identity** | Badge, directory, leaderboard, founder status | Status revoked, name removed | "You're one of us. Don't leave." |

## Day 75-90 "Don't Lose It" Sequence

| Day | Channel | Hook | Core Message |
|-----|---------|------|--------------|
| 75 | Email | Pipeline | "15 days until your pipeline freezes. 3 hot leads waiting." |
| 78 | Email | Video Library | "Your 18 video reports are searchable forever. Or not." |
| 81 | Zoom | Club | "Founder members only after Day 90. Who's staying?" |
| 84 | Email | Lead Page | "47 leads hit your page this month. Don't let them 404." |
| 85 | Push | Analytics | "Your ROI: $312 per GHT dollar. Keep tracking?" |
| 87 | SMS | Urgency | "3 days. Your TrafficStreemz life pauses. Or continues." |
| 88 | Email | Loss Aversion | "What you built: 47 leads, 18 reports, 1 recruit. Keep it all for $30." |
| 89 | In-app | All Hooks | "Tomorrow: Page dark. Pipeline frozen. Club locked. [Convert Now]" |
| 90 | Final | All | "Midnight deadline. Convert to keep everything." |

## Hook Audit (Day 45 Automated Checkpoint)

```python
IF leads_captured < 5          → "Your page is live but quiet. Drive traffic."
IF crm_videos_processed < 5    → "Missing the video shortcut. Upload one today."
IF webinars_attended == 0      → "Next Zoom is Tuesday. Your tribe is waiting."
IF funnel_optins == 0          → "No pipeline yet. Fix your GHT → page connection."
IF recordings_watched == 0     → "Missed crypto webinar? 45-min replay ready."
```

**Goal:** Every trial user engages ≥ 3 hooks by Day 45.

## CRM Video Summarization Feature (Killer Differentiator)

### The Problem
Network marketers have **dozens of training videos** (company trainings, upline calls, product deep-dives, compliance). Watching 25 long videos/month = 20+ hours. Most don't do it.

### The Solution
**CRM consumes 25 videos/month → outputs searchable text reports**

| Input | Output |
|-------|--------|
| MP4/YouTube/Zoom/Vimeo links | Executive summary (2-3 paragraphs) |
| Company training videos | Key action items + timestamps |
| Upline strategy calls | Decisions made + next steps |
| Product deep-dives | Talking points + objection handlers |
| Compliance updates | Must-know rules + deadlines |

### Technical Spec
- **Limit:** 25 videos/month per trial user (50/month for paid)
- **Input:** URL upload or file upload (max 2GB/video)
- **Processing:** Async queue → transcript → LLM summarization → structured report
- **Output:** Markdown report in CRM contact/lead record + searchable index
- **Notifications:** "Your video report is ready" email/in-app

### Value Prop
> "Don't watch 20 hours of training. Read the 10-minute report. Your CRM does the homework for you."

## Lead Capture Page (Personal Funnel)

### Provisioning
- **URL:** `trafficstreemz.com/u/{username}` (or subdomain `{username}.trafficstreemz.com`)
- **Auto-created** on trial start
- **Pre-loaded** with TrafficStreemz funnel (3 income streams + Systeme.io learning path)
- **UTM tracking** auto-appended: `?utm_source=trafficstreemz&utm_medium=lead_capture&utm_campaign={username}`

### Features
- Mobile-responsive (tested)
- Form fields: Name, Email, Phone (optional), Best Time to Call
- Lead → auto-created in ContactFlowCRM with tags: `source=trafficstreemz`, `owner={username}`
- Thank-you page: "Check your email for the 90-day trial welcome + webinar calendar"
- A/B test ready (headline, button color, form length)

## CRM Role in Building TrafficStreemz

**The CRM IS the building tool.** During trial:

| CRM Activity | TrafficStreemz Growth |
|--------------|----------------------|
| Upload leads from GHT traffic | Pipeline fills |
| Video summaries → objection handlers | Better closes |
| Analytics → traffic source ROI | Optimize GHT spend |
| Zoom hot seats → live coaching | Duplicate downline |
| Pipeline stages → follow-up rhythm | Consistent recruiting |

## Trial State Machine (Cron Jobs)

| Cron | Frequency | Action |
|------|-----------|--------|
| `trial_expiry_check` | Daily 6 AM | Find trials where `trial_ends_at <= NOW() + 15 days` → trigger conversion sequence |
| `hook_audit` | Daily 6 AM | Run Day 45 hook audit per user → trigger interventions |
| `conversion_sequence` | Per user | Days 75-90 email/SMS/push sequence |
| `trial_expiry` | Daily midnight | Expire trials at Day 90 → downgrade access |
| `video_processing` | On upload | Queue → transcript → LLM → report → notify |
| `ght_click_sync` | Hourly | Pull GHT clicks → attribute to member funnel → update analytics |

## Database Schema (blog_manager.trafficstreemz)

Key trial columns:
- `trial_status` (none, active, expired, converted)
- `trial_started_at`, `trial_ends_at`, `trial_converted_at`, `conversion_tier`
- `ght_joined_at`, `gotbackup_joined_at` (prerequisites)
- `webinars_attended_during_trial`, `recordings_watched_during_trial`
- `leads_captured_during_trial`, `crm_videos_processed`
- `lead_capture_page_url`

## Current TrafficStreemz Stack (3 Income Streams)

1. **GotBackup** ($9.97/mo) — Data protection
2. **Oliabo** ($110/mo) — Health/wellness (EVOO + Prima)
3. **GottaHaveTraffic** ($25/$125/mo) — Traffic fuel
4. **Systeme.io** — Platform partner (60% lifetime recurring for YOU)
5. **ContactFlowCRM** — Your SaaS (free w/ TrafficStreemz, paid standalone)

**TrafficStreemz = 3 affiliate streams + 1 platform partner + 1 owned SaaS**

---

*Architecture designed: 2026-08-14 | For: TrafficStreemz workspace | Tags: funnel-architecture, trial-system, hooks, crm-video-summarization, lead-capture, conversion-sequence*