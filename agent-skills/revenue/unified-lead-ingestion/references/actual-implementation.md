# Unified Lead Ingestion — Actual Implementation (Aug 23, 2026)

## Database Tables Created

| Table | Purpose |
|-------|---------|
| `lead_captures` | Deduplicated current state of leads (one row per email) |
| `identity_evidence` | Append-only log of verification evidence (25 types across 4 stages) |
| `identities` | Unified identity spine (one human = one identity across all systems) |
| `evidence_weights` | 25 evidence types with weights, stages, manual flags |

## Ingestion Function

```sql
-- Core function: ingest_lead_capture()
-- Handles: dedup, touchpoint merge, affiliate cascade, identity resolution
SELECT * FROM ingest_lead_capture(
    p_email, p_first_name, p_last_name, p_full_name, p_phone,
    p_source_system, p_source_page, p_campaign_id, p_affiliate_id,
    p_ip, p_user_agent, p_fingerprint, p_referrer,
    p_utm_source, p_utm_medium, p_utm_campaign, p_utm_content
);
```

## Identity Resolution (`resolve_identity()`)

Priority order:
1. Exact email match
2. Exact phone match
3. IP subnet (/24) cross-reference (30-day window)
4. Create new identity

## Affiliate Attribution (First-Touch + 90-Day Cascade)

```json
{
  "first_affiliate_id": "aff_123",
  "affiliate_window_ends_at": "2026-11-21T10:00:00Z",
  "affiliate_queue": [{"affiliate_id": "aff_456", "starts_at": "2026-11-21T10:00:00Z"}],
  "current_affiliate_id": "aff_123"  // computed via trigger
}
```

Cascade: Affiliate 1 (90 days) → Affiliate 2 (90 days) → Brian (permanent)

## Anti-Gaming Layers (v1 Mandatory)

| Layer | Implementation |
|-------|----------------|
| IP + /24 subnet | Server middleware, flags VPN/datacenter |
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

## API Contract

```
POST /api/v1/leads/capture
Content-Type: application/json
X-API-Key: mf_xxx...
```

### Required Fields
```json
{
  "email": "john@example.com",
  "source_system": "trafficstreemz",
  "source_page": "trial_signup_v1",
  "campaign_id": "trafficstreemz_90day_aug2026",
  "affiliate_id": "aff_123"
}
```

### Response
```json
// New lead
{ "success": true, "lead_id": "uuid", "deduped": false, "message": "New lead created" }

// Duplicate
{ "success": true, "lead_id": "uuid", "deduped": true, "message": "Lead merged with existing record" }
```

## Source System Values (from money_flow_systems)

- `trafficstreemz`, `cryptostreemz`, `contactflowcrm`, `gotbackup`, `oliabo`
- `real_estate`, `trading_desk`, `affiliate_partnerships`, `muncheye`
- `content_audience`, `hardware_ecosystem`, `ai_appliance_stack`, `incubator`

## Source Page Naming

`{system}_{offer}_{version}` → `trafficstreemz_trial_v1`, `cryptostreemz_free_v1`, `cfcrm_demo_v1`

## People Unified Integration

- **Database**: `people_unified` (209M people, 615K emails, 2.8M WhatsApp)
- **Pipelines**: 9 pipelines, 6.7M+ prospects (`trafficstreemz`: 4.6M, `oliabo_nashville`: 829K, etc.)
- **Email tracking**: `email_tracking`, `link_tracking` tables (7.5M emails)
- **Bridge needed**: Pipeline suspects → Campaign claim → Outreach → Lead capture → money_flow