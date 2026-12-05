# TrafficStreemz Targeting Strategy

## Overview

TrafficStreemz is a $30/mo paid-only membership system with a 90-day free trial. Entry requires joining GottaHaveTraffic ($25/$125/mo) + GotBackup ($9.97/mo). The funnel converts trial members via 7 psychological hooks.

## Target Audience Profile

**Primary:** People already in MLM/health pipelines who want traffic + systems
**Secondary:** Crypto/forex traders who want lead generation systems
**Tertiary:** Real estate/investment professionals who buy leads

## Pipeline Intersection Strategy

### Tier 1: Oliabo Pipeline Members (5.2M people)
- Already in health/wellness MLM (Oliabo)
- High intent for: GotBackup, GHT, Systeme.io
- Phone-first outreach (from lead_scraper.oliabo_leads)

### Tier 2: Crypto Intelligence Pipeline (when created)
- Active crypto/forex traders
- Need: Lead gen systems, traffic, CRM
- High value for TrafficStreemz webinars + investing content

### Tier 3: GotBackup Pipeline (when created)
- Already paying for backup + email
- Natural upsell: GHT traffic, Systeme.io, TrafficStreemz

### Tier 4: GotTraffic Pipeline (when created)
- Already buying clicks
- Need: Funnel, CRM, conversion optimization

## Scoring Model (0-100 per interest)

| Signal | Oliabo | GotBackup | Systems | Crypto | MLM |
|--------|--------|-----------|---------|--------|-----|
| In `oliabo` pipeline | +50 | +10 | +5 | 0 | +20 |
| In `got_backup` pipeline | +10 | +50 | +20 | 0 | +10 |
| In `crypto_forex` pipeline | 0 | +5 | +10 | +50 | +5 |
| In `got_traffic` pipeline | +5 | +10 | +40 | 0 | +10 |
| `mlm_signals` from social | +20 | +5 | +5 | 0 | +50 |
| Has phone | +5 | +5 | +5 | 0 | +5 |
| Has email | +5 | +5 | +5 | +5 | +5 |

## Composite Score = Weighted Sum

- **Oliabo Score** × 1.0 (primary product)
- **GotBackup Score** × 0.8
- **Systems Score** × 0.7
- **Crypto Score** × 0.6
- **MLM Score** × 0.9

**Top 20% composite = priority outreach**

## Channel Strategy

| Audience | Primary Channel | Secondary |
|----------|-----------------|-----------|
| Oliabo scraped leads (324K) | SMS/Voice | Email (0.6%) |
| Pipeline members (210M) | SMS/Email | Voice |
| Crypto pipeline (new) | Email/SMS | Webinar invite |
| GotBackup customers | Email/SMS | Systeme.io upsell |

## 90-Day Trial Conversion Hooks

1. **Lead Capture Page** — Personal funnel, 50+ leads → "Keep your page live"
2. **CRM Pipeline** — 15+ contacts staged → "Don't lose your rhythm"
3. **Video Summaries** — 20+ reports → "Your second brain"
4. **Analytics** — Conversion rates, ROI → "Stop guessing"
5. **2x Monthly Zoom** — Tribe, accountability → "Your tribe meets 2x/mo"
6. **Webinar Recordings** — 12 sessions → "Market moves fast"
7. **Club Identity** — Badge, leaderboard → "You're one of us"

## Day 75-90 Conversion Sequence

| Day | Channel | Hook | Message |
|-----|---------|------|---------|
| 75 | Email | Pipeline | "15 days until pipeline freezes. 3 hot leads waiting." |
| 78 | Email | Video Library | "Your 18 reports searchable forever. Or not." |
| 81 | Zoom | Club | "Founder members only after Day 90." |
| 84 | Email | Lead Page | "47 leads hit your page. Don't let them 404." |
| 85 | Push | Analytics | "ROI: $312 per GHT dollar. Keep tracking?" |
| 87 | SMS | Urgency | "3 days. Access expires. One click to stay." |
| 88 | Email | Loss Aversion | "What you built: 47 leads, 18 reports, 1 recruit. Keep for $30." |
| 89 | In-app | All | "Tomorrow: Page dark. Pipeline frozen. [Convert Now]" |
| 90 | Final | All | "Midnight deadline. Convert to keep everything." |

## Target Table: blog_manager.trafficstreemz_target_audience

```sql
CREATE TABLE blog_manager.trafficstreemz_target_audience (
    audience_id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_table VARCHAR(50),           -- 'lead_scraper.oliabo_leads', 'people.pipelines'
    source_id VARCHAR(100),             -- original PK
    full_name TEXT,
    phone TEXT,                         -- PRIMARY contact
    email TEXT,                         -- rare
    city TEXT,
    state TEXT,
    pipeline VARCHAR(100),              -- e.g., 'oliabo_edina'
    pipeline_status VARCHAR(50),        -- suspect, prospect, customer
    interest_oliabo INT DEFAULT 0,
    interest_gotbackup INT DEFAULT 0,
    interest_systems_leads INT DEFAULT 0,
    interest_crypto_forex INT DEFAULT 0,
    interest_mlm_network INT DEFAULT 0,
    interest_ai INT DEFAULT 0,
    composite_score INT DEFAULT 0,
    status VARCHAR(20) DEFAULT 'new',   -- new, contacted, trial, converted, dead
    imported_at TIMESTAMPTZ DEFAULT NOW(),
    last_contacted_at TIMESTAMPTZ
);
```

## Import Priority Order

1. **lead_scraper.oliabo_leads** (324K) — phone-first, high Oliabo score
2. **people.pipelines** Oliabo members (5.2M) — pipeline status, multi-pipeline
3. **crypto_forex pipeline** (when created) — high crypto score
4. **got_backup pipeline** (when created) — high GotBackup score
5. **got_traffic pipeline** (when created) — high Systems score

## Exclusion Rules

- **Le-Vel** — Removed per Brian 2026-08-14
- **AWeber/GetResponse/GHL/ClickFunnels** — Competitors, don't promote
- **Postmark/Amazon SES/Mandrill** — Not MLM-friendly
- **Duplicate phones** — Dedupe by phone (primary key)
- **Do-not-contact** — Respect opt-outs

## KPIs

| Metric | Target |
|--------|--------|
| Trial → Paid conversion | ≥40% |
| Day 30 retention | ≥80% |
| Day 60 retention | ≥70% |
| Avg hooks engaged | ≥4 of 7 |
| Video summaries/mo | ≥15 |
| Zoom attendance | ≥50% |
| Leads captured/trial | ≥10 |