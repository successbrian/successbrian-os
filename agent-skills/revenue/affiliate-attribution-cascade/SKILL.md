---
name: affiliate-attribution-cascade
description: "Affiliate commission tracking with 90-day cascade to Brian."
version: "1.0.0"
author: altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Affiliate Attribution Cascade — Class-Level Skill

## When to Use
- Tracking affiliate commissions across all money_flow systems
- Implementing the 90-day cookie window with cascade to Brian
- Attributing conversions to correct affiliate
- Building affiliate dashboards and payout reports

## Core Rules

### Attribution Model
- **First-touch**: The first affiliate to bring a lead gets credit
- **Cookie window**: 90 days per affiliate
- **Cascade**: Affiliate A (days 1-90) → Affiliate B (days 91-180) → Brian (day 181+)
- **Trigger**: Conversion event = "Join" (paid signup, trial start, enrollment)

### Affiliate Queue
When a lead has multiple affiliates over time:
```json
"affiliate_queue": [
  {"affiliate_id": "aff_123", "starts_at": "2026-08-23T10:00:00Z", "ends_at": "2026-11-21T10:00:00Z"},
  {"affiliate_id": "aff_456", "starts_at": "2026-11-21T10:00:00Z", "ends_at": "2026-02-19T10:00:00Z"},
  {"affiliate_id": "brian", "starts_at": "2026-02-19T10:00:00Z", "ends_at": null}
]
```

### Current Attribution
At any moment, `current_affiliate_id` and `affiliate_window_ends_at` determine who gets commission if conversion happens NOW.

## Database Integration

### leads table fields (from unified-lead-ingestion)
```sql
first_affiliate_id TEXT,              -- first touch affiliate (nullable = Brian)
first_touch_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
current_affiliate_id TEXT,            -- who gets credit NOW
affiliate_window_ends_at TIMESTAMPTZ, -- when current affiliate's window expires
affiliate_queue JSONB DEFAULT '[]',   -- cascade queue
```

### Commission Tracking (money_flow)
```sql
-- When conversion happens, create transaction in money_flow
INSERT INTO money_flow (transaction_type, category, amount, description, system, stream_group, 
  affiliate_id, lead_id, conversion_event)
VALUES ('income', 'affiliate_systemeio', 49.00, 'Affiliate commission - Systeme.io signup', 
  'affiliate_partnerships', 'ap_evergreen', 'aff_123', 'lead_abc123', 'trial_start');
```

## Cascade Logic (Pseudocode)

```python
def get_current_affiliate(lead):
    now = datetime.utcnow()
    
    # Check if current affiliate's window is still valid
    if lead.current_affiliate_id and lead.affiliate_window_ends_at:
        if lead.affiliate_window_ends_at > now:
            return lead.current_affiliate_id
    
    # Pop from queue
    queue = lead.affiliate_queue or []
    while queue:
        next_aff = queue.pop(0)
        if next_aff["ends_at"] is None or next_aff["ends_at"] > now:
            # Update lead
            lead.current_affiliate_id = next_aff["affiliate_id"]
            lead.affiliate_window_ends_at = next_aff["ends_at"]
            lead.affiliate_queue = queue
            return next_aff["affiliate_id"]
    
    # Fallback to Brian
    lead.current_affiliate_id = "brian"
    lead.affiliate_window_ends_at = None
    return "brian"
```

## Conversion Events by System

| System | Conversion Event | Commission Type |
|--------|------------------|-----------------|
| `trafficstreemz` | Trial start (GHT + GotBackup verified) | $0 (free trial) → $30/mo recurring |
| `cryptostreemz` | Free tier signup | $0 → affiliate commission on upgrades |
| `contactflowcrm` | Paid subscription | % of monthly |
| `gotbackup` | Enrollment | MLM override + affiliate |
| `oliabo` | Enrollment | MLM override + affiliate |
| `real_estate` | Deal close | % of assignment fee |
| `trading_desk` | Funded account | % of profits |
| `affiliate_partnerships` | External signup | % per program |

## Commission Payout Workflow

1. **Conversion detected** → `get_current_affiliate(lead)` → `current_affiliate_id`
2. **Create money_flow transaction** with `affiliate_id = current_affiliate_id`
3. **Update lead** → `converted_at`, `conversion_tier`, `status = 'converted'`
4. **Affiliate dashboard** → shows pending/paid commissions
5. **Payout cycle** → weekly/biweekly batch payout

## Anti-Gaming (from unified-lead-ingestion)

- **First-touch only** — no last-touch override
- **Hard sponsor lock** — once attributed, immutable (audit log required for manual override)
- **Phone verification at conversion** — prevents email switching
- **IP/fingerprint cross-reference** — catches same person, new email

## Related Skills
- `unified-lead-ingestion` — Feeds leads with affiliate_id
- `money-flow-taxonomy` — Commission streams in affiliate_partnerships system
- `unified-enrichment-engine` — Enriches affiliate profiles