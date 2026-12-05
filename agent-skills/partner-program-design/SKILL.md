---
name: partner-program-design
description: Build multi-business referral and commission programs.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Partner Program Design

Use when building influencer, partner, referral, or affiliate programs spanning multiple businesses.

## Core Concept
A partner joins ONE business but earns commissions on ALL their referrals regardless of which business the referred user joins.

## Standard Schema

### 1. Partner Registry Table
```sql
CREATE TABLE partner_registry (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    primary_business VARCHAR(100),
    commission_rate DECIMAL(5,4) DEFAULT 0.25,
    status VARCHAR(20) DEFAULT 'active',
    join_date DATE,
    payout_method VARCHAR(50),
    unique_id VARCHAR(50) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 2. Referral Attribution Table
```sql
CREATE TABLE referral_attribution (
    id SERIAL PRIMARY KEY,
    partner_id INT REFERENCES partner_registry(id),
    referred_id INT,
    referred_email VARCHAR(255),
    target_business VARCHAR(100),
    referral_code VARCHAR(50),
    source_url TEXT,
    signed_up_at TIMESTAMP DEFAULT NOW()
);
```

### 3. Commission Ledger Table
```sql
CREATE TABLE commission_ledger (
    id SERIAL PRIMARY KEY,
    partner_id INT REFERENCES partner_registry(id),
    referral_id INT REFERENCES referral_attribution(id),
    business VARCHAR(100),
    gross_amount DECIMAL(10,2),
    commission_rate DECIMAL(5,4),
    commission_amount DECIMAL(10,2),
    status VARCHAR(20) DEFAULT 'pending',
    period_end DATE,
    paid_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 4. Attribution Extension
Add to existing `leads` table:
- `influencer_id` INT (foreign key to partner_registry)
- `referral_code` VARCHAR(50)

## Attribution Flow
1. Partner gets unique referral code
2. Code embedded in promotional links
3. Capture code from URL/cookie on sign-up
4. Insert into `referral_attribution` with `target_business`
5. When revenue hits any business, query attribution for the user
6. Insert commission into `commission_ledger` at agreed rate

## Revenue Attribution Pattern
- Revenue events table must include `influencer_id` or `referral_code` column
- Query: `SELECT r.partner_id FROM referral_attribution r WHERE r.referred_email = :email AND r.target_business = :business`
- Calculate commission and insert into ledger

## Existing Schema Gaps to Check
1. `crypto_influencers` — too narrow, crypto-specific schema
2. `affiliate_optimization` — exists but empty, wrong purpose
3. `funnels` — exists but empty, no partner attribution
4. `revenue_events` — exists but empty, no influencer tracking
5. `leads` — no influencer/referral columns

## Influencer Skin Architecture
Dashboard showing: total referrals, pending commissions, earnings, active codes, business-agnostic view, real-time tracking, payout history, conversion rates, top-performing codes.

## Common Pitfalls
- Don't assume influencers only promote the business they joined
- Revenue attribution must work across business boundaries
- Don't use `crypto_influencers` table for general partners
- Revenue tracking must be implemented first — without it, commissions are fiction