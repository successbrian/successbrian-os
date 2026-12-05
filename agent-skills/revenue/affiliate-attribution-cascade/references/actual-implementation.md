# Affiliate Attribution Cascade — Actual Implementation (Aug 23, 2026)

## Database Implementation

### Lead Capture Fields (in lead_captures table)
```sql
first_affiliate_id TEXT,              -- first touch affiliate (nullable = Brian)
first_touch_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
current_affiliate_id TEXT,            -- who gets credit NOW
affiliate_window_ends_at TIMESTAMPTZ, -- when current affiliate's window expires
affiliate_queue JSONB DEFAULT '[]',   -- cascade queue: [{"affiliate_id": "aff_456", "starts_at": "..."}]
```

### Cascade Logic (Implemented in ingest_lead_capture)

```sql
-- When lead already exists, determine current affiliate:
-- 1. If first_affiliate_id exists AND window not expired → first affiliate
-- 2. If window expired AND queue has entries → next affiliate in queue
-- 3. If no queue or queue exhausted → 'brian' (permanent fallback)
```

### Cascade Rules (Implemented)

| Rule | Implementation |
|------|----------------|
| First-touch attribution | `first_affiliate_id` immutable after first touch |
| 90-day window per affiliate | `affiliate_window_ends_at = first_touch_at + 90 days` |
| Cascade to next affiliate | `affiliate_queue` JSONB array, FIFO |
| Brian fallback | `current_affiliate_id = 'brian'` when queue exhausted |
| Sponsor lock | `sponsor_locked` boolean on identities table, Brian-only override |

### Conversion Attribution (in money_flow)

```sql
INSERT INTO money_flow (transaction_type, category, amount, description, 
  system, stream_group, affiliate_id, lead_id, conversion_event)
VALUES ('income', 'affiliate_systemeio', 49.00, 'Affiliate commission', 
  'affiliate_partnerships', 'ap_evergreen', 'aff_123', 'lead_abc123', 'trial_start');
```

### Commission Tracking per System

| System | Conversion Event | Stream | Commission Type |
|--------|------------------|--------|-----------------|
| trafficstreemz | Trial start (GHT+GotBackup verified) | ts_subscription | $0 trial → $30/mo recurring |
| cryptostreemz | Free tier signup | cs_subscription | $0 → affiliate on upgrades |
| contactflowcrm | Paid subscription | cfcrm_trials | % of monthly |
| gotbackup | Enrollment | gb_personal | MLM override + affiliate |
| oliabo | Enrollment | ob_personal | MLM override + affiliate |
| real_estate | Deal close | re_wholesale | % of assignment fee |
| trading_desk | Funded account | td_crypto | % of profits |
| affiliate_partnerships | External signup | ap_evergreen | % per program |

## Database Functions

### ingest_lead_capture()
- Handles dedup by email
- Merges touchpoints
- Resolves identity (email → phone → IP subnet)
- Applies affiliate cascade logic
- Creates identity_evidence for email_verified (10 pts)

### resolve_identity()
Priority: email → phone → IP subnet (/24, 30-day window) → new identity

### Current Affiliate Computation
```sql
current_affiliate_id TEXT GENERATED ALWAYS AS (
    CASE 
        WHEN first_affiliate_id IS NULL THEN 'brian'
        WHEN affiliate_window_ends_at IS NULL OR now() < affiliate_window_ends_at THEN first_affiliate_id
        WHEN affiliate_queue IS NOT NULL AND jsonb_array_length(affiliate_queue) > 0 
             AND (affiliate_queue->0->>'starts_at')::timestamptz <= now() 
        THEN affiliate_queue->0->>'affiliate_id'
        ELSE 'brian'
    END
) STORED
```

## Anti-Gaming (Implemented in v1)

| Layer | Implementation |
|-------|----------------|
| IP + /24 subnet tracking | Server middleware, flags VPN/datacenter |
| Email domain reputation | Block disposable, flag free, reject role prefixes |
| Cross-reference existing leads | Match phone, IP, fingerprint, name+zip |
| Sponsor lock (hard) | Immutable after first conversion; Brian override only |
| Phone verification | At conversion (not capture), SMS/WhatsApp OTP |

## Touchpoint History (Auto-Merged)

```json
"touchpoints": [
  {"source_system": "trafficstreemz", "source_page": "trial_signup_v1", "affiliate_id": "aff_123", "timestamp": "2026-08-23T10:00:00Z"},
  {"source_system": "cryptostreemz", "source_page": "free_tier_v1", "affiliate_id": null, "timestamp": "2026-08-24T14:00:00Z"}
]
```

## Verification Evidence (25 Types, 4 Stages)

| Stage | Evidence Types | Weight |
|-------|----------------|--------|
| 1: Lead Capture | email_verified (10), email_domain_reputation (5), ip_subnet_clean (5), device_fingerprint_new (5), no_crossref_match (5) | 0-25 |
| 2: Engagement | phone_otp_verified (15), social_google_verified (10), social_facebook_verified (8), email_click_engagement (3), webinar_attended (5) | 25-50 |
| 3: Conversion | stripe_identity_verified (30), totp_enabled (15), payment_method_verified (10) | 50-75 |
| 4: Mature | document_verified (10), video_call_completed (10), consistent_behavior_30d (10) | 75-100 |

Trust tiers: unverified (0-24), basic (25-49), verified (50-74), high_trust (75-89), maximum (90-100)