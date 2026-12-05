# TrafficStreemz 90-Day Trial Funnel — Complete Spec

**Created:** 2026-08-14  
**Status:** DESIGN COMPLETE — Ready for Build  
**Source:** AnythingLLM workspace `trafficstreemz` — `TrafficStreemz_90Day_Trial_Spec.md` + `TrafficStreemz_Hook_Strategy.md`

---

## The Offer: "Get TrafficStreemz Free for 90 Days"

### Entry Requirements (User Must Do):
1. **Join GottaHaveTraffic** ($25 or $125/mo) — traffic source
2. **Join Got Backup** ($9.97/mo) — data protection anchor

### What They Get FREE for 90 Days:
| Benefit | Details |
|---------|---------|
| **TrafficStreemz Membership** | Full access ($30/mo value) |
| **2x Monthly Live Webinars** | Crypto + Forex investing (attend live) |
| **Webinar Recordings** | Watch anytime during trial |
| **Lead Capture Page** | Personal `trafficstreemz.com/u/username` page |
| **CRM Access (ContactFlowCRM)** | Upload leads, manage pipeline, track activity |
| **CRM Video Summarization** | **25 videos/month → text reports** (key differentiator) |

---

## The 90-Day Trial Mechanics

### Trial Flow:
```
Day 0: User signs up for GHT + GotBackup
       → Trial starts (trial_status = 'active')
       → trial_started_at = NOW()
       → trial_ends_at = NOW() + 90 days
       → Lead capture page provisioned
       → CRM access granted (ContactFlowCRM)
       → Webinar calendar access granted

Days 1-90: Full access to all TrafficStreemz features
           → Track: webinars_attended_during_trial
           → Track: recordings_watched_during_trial
           → Track: leads_captured_during_trial
           → Track: crm_videos_processed (max 25/mo)

Day 90: Trial ends
        → trial_status = 'expired' (if no action)
        → OR trial_status = 'converted' → subscription starts
        → trial_converted_at = NOW()
        → conversion_tier = 'TrafficStreemz_30'
```

### Trial Conversion Logic:
- **Auto-convert** if user wants to continue → $30/mo subscription
- **Downgrade path:** Keep GHT + GotBackup, lose TrafficStreemz access
- **Upgrade path:** Add Oliabo, Systeme.io

---

## CRM Video Summarization Feature (Killer Differentiator)

### The Problem:
Network marketers have **dozens of training videos** (company trainings, upline calls, product deep-dives, compliance). Watching 25 long videos/month = 20+ hours. Most don't do it.

### The Solution:
**CRM consumes 25 videos/month → outputs searchable text reports**

| Input | Output |
|-------|--------|
| MP4/YouTube/Zoom/Vimeo links | Executive summary (2-3 paragraphs) |
| Company training videos | Key action items + timestamps |
| Upline strategy calls | Decisions made + next steps |
| Product deep-dives | Talking points + objection handlers |
| Compliance updates | Must-know rules + deadlines |

### Technical Spec:
- **Limit:** 25 videos/month per trial user (50/month for paid)
- **Input:** URL upload or file upload (max 2GB/video)
- **Processing:** Async queue → transcript → LLM summarization → structured report
- **Output:** Markdown report in CRM contact/lead record + searchable index
- **Notifications:** "Your video report is ready" email/in-app

### Value Prop:
> "Don't watch 20 hours of training. Read the 10-minute report. Your CRM does the homework for you."

---

## Lead Capture Page (Personal Funnel)

### Provisioning:
- **URL:** `trafficstreemz.com/u/{username}` (or subdomain `{username}.trafficstreemz.com`)
- **Auto-created** on trial start
- **Pre-loaded** with TrafficStreemz funnel (3 income streams + Systeme.io learning path)
- **UTM tracking** auto-appended: `?utm_source=trafficstreemz&utm_medium=lead_capture&utm_campaign={username}`

### Features:
- Mobile-responsive (tested)
- Form fields: Name, Email, Phone (optional), Best Time to Call
- Lead → auto-created in ContactFlowCRM with tags: `source=trafficstreemz`, `owner={username}`
- Thank-you page: "Check your email for the 90-day trial welcome + webinar calendar"
- A/B test ready (headline, button color, form length)

---

## CRM Role in Building TrafficStreemz

**The CRM IS the building tool.** During trial:

| CRM Activity | TrafficStreemz Growth |
|--------------|----------------------|
| Upload leads from GHT traffic | Pipeline fills |
| Video summaries of trainings | Faster skill acquisition |
| Pipeline stages (New → Contacted → Presented → Closed) | Tracks recruiting progress |
| Daily tasks / reminders | Consistency (the #1 MLM killer) |
| Team view (downline tracking) | Duplication visibility |
| Compliance reports | Safe scaling |

**Tagline:** *"Your CRM doesn't just store leads. It builds your TrafficStreemz business."*

---

## Database Tracking (cfcrm_trials + cfcrm_lead_pages + cfcrm_video_summaries)

```sql
-- Trial tracking
trial_status              VARCHAR(50) DEFAULT 'none'  -- none, active, expired, converted
trial_started_at          TIMESTAMPTZ
trial_ends_at             TIMESTAMPTZ
trial_converted_at        TIMESTAMPTZ
conversion_tier           VARCHAR(50)  -- TrafficStreemz_30, etc.

-- Prerequisite joins
ght_joined_at             TIMESTAMPTZ
gotbackup_joined_at       TIMESTAMPTZ

-- Trial usage metrics
webinars_attended_during_trial      INTEGER DEFAULT 0
recordings_watched_during_trial     INTEGER DEFAULT 0
leads_captured_during_trial         INTEGER DEFAULT 0
crm_videos_processed                INTEGER DEFAULT 0  -- 25/mo limit

-- Lead capture page
lead_capture_page_url   VARCHAR(500)
```

---

## Email/Communication Sequence (90 Days)

| Day | Trigger | Content |
|-----|---------|---------|
| 0 | Trial start | Welcome + login + lead capture page URL + webinar calendar |
| 1 | Morning | "Your first video summary is ready" (onboarding video) |
| 3 | - | "How to use your lead capture page with GHT traffic" |
| 7 | Week 1 | Weekly progress: leads captured, webinars attended, videos processed |
| 14 | Week 2 | "Mid-trial check-in: Are you on track for 3 recruits?" |
| 21 | Week 3 | Video: "Advanced recruiting with CRM pipeline" |
| 30 | Month 1 | Monthly report + "First 30 days results" |
| 45 | - | "Systeme.io setup walkthrough" (partner integration) |
| 60 | Month 2 | "Duplication: Teaching your team the CRM" |
| 75 | - | "Trial ending in 15 days — secure your $30/mo rate" |
| 85 | - | "Final 5 days: Convert now, keep your lead capture page" |
| 90 | Trial end | "Your trial ended. Convert to keep everything." |
| 91 | Post-trial | "Last chance: 48 hours to convert at trial rate" |

---

## Conversion Metrics (Success Criteria)

| Metric | Target |
|--------|--------|
| Trial → Paid conversion | ≥ 40% |
| Avg leads captured during trial | ≥ 15 |
| Avg webinars attended | ≥ 4 of 6 |
| Avg videos processed | ≥ 15 of 25/mo |
| Time to first recruit | ≤ 21 days |
| 90-day revenue per trial user (all streams) | ≥ $150 |

---

## The Hook Portfolio (What They Lose If They Don't Convert)

| Hook | What They Build During Trial | What They Lose on Expiry | Retention Lever |
|------|------------------------------|---------------------------|-----------------|
| **1. Lead Capture Page** | Personal funnel + 50+ leads captured | Page goes dark, leads orphaned | "Your leads stay. Your page stays. Just convert." |
| **2. CRM Pipeline** | 15+ contacts organized, tagged, staged | Pipeline frozen, no new activity | "Don't lose your follow-up rhythm." |
| **3. Video Summaries** | 20+ video reports in searchable library | Library locked, no new processing | "Your knowledge base. Built for you." |
| **4. Analytics Dashboard** | Conversion rates, traffic ROI, source attribution | Dashboard goes read-only | "Stop guessing. Keep knowing." |
| **5. 2x Monthly Zoom Calls** | Community, accountability, live Q&A | Kicked from calls, no replay access | "Your tribe meets twice a month. Stay in the room." |
| **6. Webinar Recordings** | 6+ crypto/forex sessions archived | Recordings locked | "Market moves fast. Keep the edge." |
| **7. "Club" Identity** | Badge, profile, member directory, leaderboard | Status revoked, name removed | "You're one of us. Don't leave the club." |

---

## Build Checklist

### Phase 1: Infrastructure
- [ ] Trial status machine (state transitions, cron job for day-90 expiry)
- [ ] Lead capture page generator (subdomain + funnel template)
- [ ] CRM video summarization pipeline (upload → queue → transcript → LLM → report)
- [ ] 25/month limit enforcement + upgrade path

### Phase 2: Funnel
- [ ] GHT + GotBackup signup flow → trial auto-provision
- [ ] Welcome email sequence (90-day drip)
- [ ] Webinar calendar integration (Zoom + recording storage)
- [ ] Trial conversion page (one-click $30/mo)

### Phase 3: Analytics
- [ ] Trial cohort dashboard (conversion by source, activity, videos used)
- [ ] CRM video processing dashboard (queue depth, success rate, user satisfaction)
- [ ] Lead capture page A/B test framework

---

## Competitive Moat

| Feature | SAGA | TrafficStreemz |
|---------|------|----------------|
| Trial | 7 days | **90 days** |
| Traffic included | No | **Yes (GHT)** |
| Lead capture page | Generic | **Personal + pre-loaded** |
| CRM video summaries | **No** | **25/mo → reports** |
| Investing education | No | **Crypto + Forex webinars** |
| 3 income streams | No | **Built-in funnel** |
| Systeme.io learning | No | **Integrated curriculum** |