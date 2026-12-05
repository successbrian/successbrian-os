# TrafficStreemz — Finalized Skin Architecture (Aug 14, 2026)

## Overview
**Name:** TrafficStreemz.com (verified available via whois)
**Tier:** $30/mo, **paid-only, no free tier** (intentional gate — keeps room serious)
**Positioning:** "Traffic in. Streams out." — traffic is the fuel; the skin converts it into income streams.

## Core Architecture (7 Layers)
1. **GotBackup** — $9.97/mo (6TB cloud backup) — data/security
2. **Oliabo** — $110/mo (EVOO + Prima 5-pill daily pack) — health/wellness
3. **GottaHaveTraffic** — $25 or $125/mo — traffic fuel (commodity vendor)
4. **Le-Vel (Thrive)** — supplements + Mr Fresh meals — health/nutrition
5. **Legacy Builder** — 5th stream (TBD, affiliate/recurring) — NEW Aug 14
6. **Systeme.io** — **Platform partner** — 60% lifetime recurring affiliate; funnel builder + email sender + automation for members
7. **ContactFlowCRM** — Your SaaS — free with TrafficStreemz, $19/$39 standalone — analytics brain on top

## Traffic Source: GottaHaveTraffic (Jeremy Duncan)
- **Reality check:** 16-day-old domain (registered July 29, 2026), anonymous whois (DomainsByProxy)
- **But:** Brian has 1 year of email history from Jeremy; he's a real marketer, serious, gets results with safelist/click-exchange recruiting
- **Traffic type:** incentivized safelist/click-exchange (List Joe, etc.) — real humans, low intent, requires relationship to convert
- **Comp plan:** $15/referral Month 1 + "100% of matrix" — matrix positions pay pennies; real money in personal recruiting
- **Role:** Commodity traffic vendor — keep at arm's length, swappable, not the brand identity

## Community Engine
- **2x weekly Zoom calls** — relationship building, active recruiting support
- **2x/month crypto + forex investing webinars** — Brian's live education (his daily trading activity monetized)
- **No free tier** — $30/mo is the filter; pre-qualifies committed members

## Systeme.io Partnership (60% Lifetime Recurring)
- **Confirmed:** 60% lifetime recurring on all plans (not 40%) — official affiliate page as of April 2026
- **Plans & commissions:** Startup ($27/mo → $16.20/mo), Webinar ($47/mo → $28.20/mo), Unlimited ($97/mo → $58.20/mo), Annual plans = higher per-month equivalent
- **Role:** Funnel builder + email sender + automation + affiliate mgmt for members
- **Integration:** ContactFlowCRM "Connect Systeme.io" button (OAuth/API) → funnel forms → Systeme.io contacts + tags → ContactFlowCRM reads opens/clicks/conversions via API → shows funnel ROI, traffic cost, revenue per lead
- **Revenue for Brian:** 60% recurring on every member's Systeme.io subscription

## ContactFlowCRM Positioning
- **Not bundled at $30/mo** — separate product, free with TrafficStreemz
- **Differentiation vs SAGA:** SAGA = daily planner + basic CRM + generic pages + locked email sender; ContactFlowCRM = funnel analytics brain (ROI, attribution, cohort, A/B) on TOP of Systeme.io (or AWeber/GetResponse)
- **Tagline:** "We don't send emails. We tell you which emails MADE MONEY."

## Legacy Builder
- **5th income stream** added Aug 14 — details TBD, affiliate/recurring model

## Database Schema (blog_manager.trafficstreemz)
All member tracking fields created: email, membership tier/status, Stripe IDs, traffic source + GHT member ID + click tracking, funnel analytics, 4 income stream statuses (now 5 + Systeme.io), recruiting metrics, Zoom/webinar attendance, engagement score, UTM attribution. Added columns: systemeio_*, legacy_builder_*.