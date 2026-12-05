# Unified Lead Capture Ingestion Contract (Aug 23, 2026)

## Overview
All lead capture pages (Systeme.io, FlexiFunnels, vibe-coded pages) POST to a unified endpoint for centralized deduplication, identity resolution, affiliate attribution, and evidence creation.

## Endpoint
```
POST https://YOUR_DOMAIN/api/v1/leads/capture
Content-Type: application/json
```

## Required Fields (Every Page Must Send)

```json
{
  "email": "john@example.com",           // REQUIRED - primary key
  "source_system": "trafficstreemz",     // REQUIRED - which system owns this lead
  "source_page": "trial_signup_v1",      // REQUIRED - your page template name
  "campaign_id": "trafficstreemz_90day", // REQUIRED - campaign for attribution
  
  // Optional but HIGHLY RECOMMENDED
  "first_name": "John",
  "last_name": "Smith", 
  "full_name": "John Smith",             // alternative to first+last
  "phone": "+15551234567",
  
  // Attribution (capture from URL params)
  "affiliate_id": "aff_123",
  "downline_id": "dl_456",
  "utm_source": "youtube",
  "utm_medium": "video_cta",
  "utm_campaign": "trafficstreemz_aug2026",
  "utm_content": "crypto_webinar_cta",
  "referrer": "https://youtube.com/watch?v=abc123",
  
  // Technical (auto-captured)
  "ip": "192.168.1.1",
  "user_agent": "Mozilla/5.0...",
  "fingerprint": "fp_abc123"
}
```

## Source System Values
Use exact `system_key` from `money_flow_systems`:
- `trafficstreemz`, `cryptostreemz`, `contactflowcrm`, `gotbackup`, `oliabo`, `real_estate`, `trading_desk`, `affiliate_partnerships`, `muncheye`, `content_audience`, `hardware_ecosystem`, `ai_appliance_stack`, `incubator`

## Source Page Naming Convention
`{system}_{offer}_{version}` → `trafficstreemz_trial_v1`, `cryptostreemz_free_v1`, `cfcrm_demo_v1`

## Response Contract
```json
// Success
{ "success": true, "lead_id": "lead_abc123", "deduped": false }

// Duplicate (same email)
{ "success": true, "lead_id": "lead_abc123", "deduped": true, "message": "Lead merged with existing record" }

// Error
{ "success": false, "error": "missing_required_field", "field": "email" }
```

## Deduplication & Attribution Logic

| Scenario | Action |
|----------|--------|
| Same email, new source_page (same system) | Merge touchpoints, keep original `created_at` |
| Same email, new affiliate_id | **First-touch** — original affiliate gets credit |
| Same email, new system | Merge: add system to `assigned_systems[]`, trigger cross-sell |
| Same email, new phone | Keep both phones, flag for verification |
| Affiliate cascade | First-touch (90 days) → Next affiliate (90 days) → Brian (permanent) |

## Database Schema

### lead_captures table
```sql
lead_captures (
  id UUID PK, identity_id FK,
  email, first_name, last_name, full_name, phone, phones[],
  first_source_system, first_source_page, first_campaign_id, first_affiliate_id, first_touch_at,
  current_affiliate_id, affiliate_window_ends_at, affiliate_queue JSONB,
  touchpoints JSONB[], assigned_systems[], status,
  ip, user_agent, fingerprint, referrer, utm_*
)
```

### identity_evidence table
```sql
identity_evidence (
  id UUID PK, identity_id FK, evidence_type, weight INTEGER,
  metadata JSONB, source_system, created_at,
  UNIQUE(identity_id, evidence_type, created_at)
)
```

### identities table (progressive verification)
```sql
identities (
  id UUID PK, email, phone, stripe_customer_id, google_sub, facebook_id UNIQUE,
  trust_score INTEGER DEFAULT 0,
  trust_tier TEXT CHECK (unverified|basic|verified|high_trust|maximum),
  verification_methods TEXT[],
  first_affiliate_id TEXT,           -- immutable after first conversion
  affiliate_window_ends_at TIMESTAMPTZ,
  affiliate_queue JSONB DEFAULT '[]',
  current_affiliate_id GENERATED ALWAYS AS (cascade logic) STORED,
  sponsor_locked BOOLEAN DEFAULT FALSE,
  risk_flags JSONB, manual_review_required BOOLEAN
)
```

## Implementation Functions

### resolve_identity(email, phone, first_name, last_name, full_name, fingerprint, ip, user_agent) → UUID
1. Exact email match
2. Exact phone match  
3. IP subnet cross-reference (last 30 days)
4. Create new identity

### ingest_lead_capture(...) → (lead_id, identity_id, deduped, message)
Handles deduplication, touchpoint merging, affiliate cascade, identity resolution, evidence creation.

## Anti-Gaming Layers (v1 - Mandatory)

| Layer | Implementation |
|-------|----------------|
| 1. IP + /24 subnet tracking | Server-side middleware, store ip, ip_subnet, is_vpn, is_datacenter |
| 2. Email domain reputation | Block disposable, flag free, reject role prefixes (info@, admin@) |
| 3. Cross-reference existing leads | Match phone, ip_subnet, fingerprint, name+zip; preserve original affiliate |
| 4. Sponsor lock (hard) | `first_affiliate_id` immutable after first conversion; override requires `manual_override_by = 'brian'` + audit |
| 5. Phone verification at conversion | Option B — only at conversion (trial start, paid signup). OTP via SMS/WhatsApp. Required before `converted_at`. |

## Implementation by Platform

| Platform | How to Configure POST |
|----------|----------------------|
| Systeme.io | Form settings → Webhook → Custom webhook URL. Map form fields to JSON. |
| FlexiFunnels | Funnel step → Webhook action → POST JSON. Native custom payload support. |
| Vibe-coded | `fetch('/api/v1/leads/capture', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(data)})` |

## Evidence Weights (Progressive Verification)

| Evidence | Weight | Stage |
|----------|--------|-------|
| email_verified | 10 | 1 |
| email_domain_reputation | 5 | 1 |
| ip_subnet_clean | 5 | 1 |
| device_fingerprint_new | 5 | 1 |
| no_crossref_match | 5 | 1 |
| phone_otp_verified | 15 | 2 |
| social_google_verified | 10 | 2 |
| social_facebook_verified | 8 | 2 |
| stripe_identity_verified | 30 | 3 |
| totp_enabled | 15 | 3 |
| document_verified | 10 | 4 |
| video_call_completed | 10 | 4 |

## Trust Tiers
- unverified: 0-24
- basic: 25-49
- verified: 50-74
- high_trust: 75-89
- maximum: 90-100