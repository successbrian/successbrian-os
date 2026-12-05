---
name: unified-lead-ingestion
description: "Lead capture from Systeme.io, FlexiFunnels, vibe pages."
version: "1.0.0"
author: altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Unified Lead Ingestion — Class-Level Skill

## CORRECTED FUNNEL MODEL (Aug 29, 2026)
This skill describes the **technical ingestion layer** — the webhook contract, deduplication, and routing. The actual business funnel model that governs HOW leads flow through the system is:

```
Content site (regional lifestyle SEO) → Lead magnet / survey capture
    ↓
Email nurture: education → trust → pre-order pitch
    ↓
Pre-order water heater (manufacturer partner) → Brian gets unit commission
    ↓
Brian closes install job with plumber → margin on labor
```

**What this skill DOES NOT describe:**
- Lead scoring / dispatch routing (not the model — education is the funnel)
- Twilio plumber dispatch workflows (wrong model)
- Survey → emergency routing (wrong model)

The webhook endpoint is the same regardless of funnel model. The routing logic after ingestion is what changes.

## When to Use
- Configuring lead capture pages (Systeme.io, FlexiFunnels, vibe-coded) to POST to unified API
- Building the ingestion API endpoint (FastAPI on port 8090)
- Defining deduplication and attribution rules
- Routing leads to appropriate money_flow systems

## Core Contract

### Endpoint
```
POST https://YOUR_DOMAIN/api/v1/leads/capture
Content-Type: application/json
```

### Required Fields (Every Page Must Send)
```json
{
  "email": "john@example.com",           // REQUIRED - primary key
  "source_system": "trafficstreemz",     // REQUIRED - which system owns this lead
  "source_page": "trial_signup_v1",      // REQUIRED - your page template name
  "campaign_id": "trafficstreemz_90day", // REQUIRED - campaign for attribution
  
  // Optional but HIGHLY RECOMMENDED
  "first_name": "John",
  "last_name": "Smith", 
  "full_name": "John Smith",
  "phone": "+155****4567",
  
  // Attribution (capture from URL params)
  "affiliate_id": "aff_123",
  "downline_id": "dl_456",
  "utm_source": "youtube",
  "utm_medium": "video_cta", 
  "utm_campaign": "trafficstreemz_aug2026",
  "utm_content": "crypto_webinar_cta",
  "referrer": "https://youtube.com/watch?v=...",
  
  // Technical (auto-captured)
  "ip": "192.168.1.1",
  "user_agent": "Mozilla/5.0...",
  "fingerprint": "fp_abc123"
}
```

### Source System Values (exact keys from money_flow_systems)
- `trafficstreemz`, `cryptostreemz`, `contactflowcrm`, `gotbackup`, `oliabo`
- `real_estate`, `trading_desk`, `affiliate_partnerships`, `muncheye`
- `content_audience`, `hardware_ecosystem`, `ai_appliance_stack`, `incubator`

### Source Page Naming Convention
`{system}_{offer}_{version}` → `trafficstreemz_trial_v1`, `cryptostreemz_free_v1`, `cfcrm_demo_v1`

### Response Contract
```json
// Success
{ "success": true, "lead_id": "lead_abc123", "deduped": false }

// Duplicate (same email)
{ "success": true, "lead_id": "lead_abc123", "deduped": true, "message": "Lead merged with existing record" }

// Error
{ "success": false, "error": "missing_required_field", "field": "email" }
```

## Deduplication & Attribution Rules

### Affiliate Attribution
- **Model**: First-touch
- **Cookie window**: 90 days per affiliate
- **Cascade**: Affiliate 1 (90 days) → Affiliate 2 (90 days) → Brian (permanent)
- **Trigger**: "Join" = conversion event (paid signup, trial start, etc.)

### Deduplication Logic
| Scenario | Action |
|----------|--------|
| Same email, new source_page (same system) | Merge touchpoints, keep original created_at |
| Same email, new affiliate_id | First-touch wins; queue next affiliate for 90-day window |
| Same email, new source_system | Merge: add system to source_systems[], trigger cross-sell |
| Same email, new phone | Keep both phones, flag for verification |
| No email, only phone | Create lead, mark email_pending |

### Touchpoint History (per lead)
```json
"touchpoints": [
  {"source_system": "trafficstreemz", "source_page": "trial_signup_v1", "campaign_id": "ts_90day", "affiliate_id": "aff_123", "timestamp": "2026-08-23T10:00:00Z"},
  {"source_system": "cryptostreemz", "source_page": "free_tier_v1", "campaign_id": "cs_free", "affiliate_id": null, "timestamp": "2026-08-24T14:00:00Z"}
]
```

## Platform Implementation

| Platform | How to Configure POST |
|----------|----------------------|
| **Systeme.io** | Form settings → "Webhook" → Custom webhook URL. Map form fields to JSON. Use Make/Zapier if native doesn't support custom JSON. |
| **FlexiFunnels** | Funnel step → "Webhook" action → POST JSON. Native support for custom payload mapping. |
| **Vibe-coded** | `fetch('/api/v1/leads/capture', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)})` — full control. |

## Anti-Gaming Layers (v1 Mandatory)

| Layer | Implementation |
|-------|----------------|
| IP + /24 subnet tracking | Server-side, always on |
| Email domain reputation | Block disposable, flag free, role accounts |
| Cross-reference existing leads | Match phone, IP, fingerprint, name+zip |
| Sponsor lock (hard, audit log) | Once attributed → immutable |
| Velocity/behavioral heuristics | Server-side |

### Phone Verification
- **When**: At conversion (not lead capture) — less friction upfront
- **Method**: SMS/WhatsApp OTP
- **VOIP blocked**: Yes

### Systeme.io / FlexiFunnels Fingerprinting
- **Approach**: Accept lower fidelity (IP + user_agent from their webhook)
- **Reason**: They don't allow custom JS on form pages

## Database Schema

### leads table (deduplicated current state)
```sql
CREATE TABLE leads (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email TEXT NOT NULL UNIQUE,
  first_name TEXT,
  last_name TEXT,
  full_name TEXT,
  phone TEXT,
  phones TEXT[] DEFAULT '{}',
  email_pending BOOLEAN DEFAULT FALSE,
  
  -- Source attribution (first touch)
  first_source_system TEXT NOT NULL,
  first_source_page TEXT NOT NULL,
  first_campaign_id TEXT NOT NULL,
  first_affiliate_id TEXT,              -- nullable = Brian
  first_touch_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  
  -- Current attribution window
  current_affiliate_id TEXT,
  affiliate_window_ends_at TIMESTAMPTZ,
  affiliate_queue JSONB DEFAULT '[]',
  
  -- All touchpoints (audit trail)
  touchpoints JSONB DEFAULT '[]',
  
  -- Enrichment & engagement
  enrichment JSONB DEFAULT '{}',
  engagement_score INTEGER DEFAULT 0,
  communication_prefs JSONB DEFAULT '{"email": true, "whatsapp": false, "sms": false}',
  
  -- Routing
  assigned_systems TEXT[] DEFAULT '{}',
  status TEXT DEFAULT 'new',
  
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);
```

### lead_ingestion table (raw append-only log)
```sql
CREATE TABLE lead_ingestion (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  payload JSONB NOT NULL,
  source_system TEXT NOT NULL,
  source_page TEXT NOT NULL,
  received_at TIMESTAMPTZ DEFAULT NOW(),
  processed BOOLEAN DEFAULT FALSE,
  lead_id UUID REFERENCES leads(id)
);
```

## Enrichment Pipeline (Post-Ingestion)
1. **Dedupe check** → merge or create lead
2. **Affiliate attribution** → first-touch, 90-day cascade
3. **Async enrichment queue** → external APIs (Clearbit, Hunter, social scrape)
4. **Communication prefs** → email opt-in, WhatsApp opt-in, SMS opt-in
5. **Routing** → assign to systems based on source_system + rules
6. **Sequence trigger** → N8N workflow for welcome sequence

## Related Skills
- `money-flow-taxonomy` — Systems that receive routed leads
- `affiliate-attribution-cascade` — Commission tracking logic
- `cfcrm-trial-engine` — Shared trial provisioning for TrafficStreemz + CryptoStreemz