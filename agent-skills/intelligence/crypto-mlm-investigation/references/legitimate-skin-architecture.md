---
pattern: Legitimate Crypto Skin Architecture (vs. MLM/Ponzi)
date: 2026-09-07
context: CryptoStreemz.com planning session — Brian Lathe ecosystem
---

# Legitimate Crypto Skin Architecture Pattern

## Core Principle
**Promote the system and education, not individual companies or guaranteed yields.** If a layered opportunity fails, users retain skills and knowledge — no lost social capital.

## Architecture Layers (Top to Bottom)

### Layer 1: Skin Brand & Mission
- **CryptoStreemz.com**: "Learn to hold, use, and grow crypto safely — no hype, no recruitment, no false promises"
- **TrafficStreemz.com**: Health/traffic vertical (parallel skin)
- **Shared**: Both owned by Brian Lathe; both plug into same core systems

### Layer 2: Traffic Source (Shared)
- **Gotta Have Traffic (GHT)**: Brian's traffic system runs FB/TikTok/Google ads
- **Targeting**: Vertical-specific audiences (crypto-interested vs health-interested)
- **Lead Magnets**: Skin-specific (e.g., "5 Crypto Scams Costing Filipinos Millions")
- **Delivery**: GHT forms → Skin-specific landing pages → Skin nurture sequences

### Layer 3: Nurture & Trust-Building (Skin-Specific)
- **Language**: Tagalog via Gina's PH team (WhatsApp/email sequences)
- **Content**: Educational only — no yield promises
- **Sequence**: 
  1. "How to Verify a Crypto Opportunity (3 Non-Negotiables)"
  2. "Realistic Yield Expectations: What 4% APY Actually Looks Like"
  3. "Your First Safe Crypto Step: Using USDC for Freelance Payments"

### Layer 4: Core Income Systems (Shared, Primary Revenue)
**Got Backup & Gotta Have Traffic as INTERNAL money-making systems:**

| System | Role in Skin | User Income Source |
|--------|--------------|-------------------|
| **Got Backup** | VA/agent selling Backup plans | Real service sales (₱300-800/sale) |
| **Gotta Have Traffic** | Local PH ad agency (FB/TikTok ads) | Client retainers (₱200-500/mo) |

- **No recruitment required** for core income
- **Verifiable**: Income from real client payments (PayPal/bank)
- **Skills-based**: Teaches real freelancing/agency skills
- **Stable**: Not dependent on crypto market cycles

### Layer 5: Optional Crypto Layers (Secondary, Educational)
**ONLY opportunities passing "Three No's Test":**
- ❌ No guaranteed yields
- ❌ No recruitment-based compensation
- ❌ No opacity (income verifiable on-chain)

**Current vetted options (Sep 2026):**
1. **Lido stETH staking** — ~4.2% APY, Ethereum consensus rewards, audited
2. **Aave USDC lending** — ~3.8% APY, borrowing demand, audited
3. **Lightning Node** — Routing fees, real payment volume, teaches Bitcoin skills

**Framing**: "Extras (≤10% of income) — first stabilize with Got Backup/GHT"

### Layer 6: Long-Term Value (Evergreen)
- Scam immunity education ("Why 'Daily Click to Earn' is Always a Red Flag")
- Real yield expectations ("What 4% APY Actually Looks Like After Fees")
- Crypto for freelancers (USDC invoicing, PH tax basics)
- Skills, not promises (Etherscan reading, hardware wallet setup)

## Anti-Patterns (What This Architecture Explicitly Rejects)

| MLM/Ponzi Pattern | This Architecture's Countermeasure |
|-------------------|-----------------------------------|
| Guaranteed yields | Only verifiable, variable protocol yields |
| Recruitment-based MLM | Zero referral bonuses, downline commissions, ranks |
| Opacity | On-chain verification required for all crypto layers |
| Daily-click breakage | Passive yield accrual (no activity gates) |
| "Recruit to vest" principal | Instant withdrawal of principal anytime |
| Anonymous team | Transparent about Brian Lathe ownership, Gina's PH team |
| Phantom dashboard numbers | Verifiable on-chain / real client payment proof |

## Wiring Specification (For Implementation)

### Lead Ingestion (Per Skin)
| Skin | Endpoint | Port | DB Table | Key Fields |
|------|----------|------|----------|------------|
| TrafficStreemz | `POST /capture/trafficstreemz` | 8096 | `public.trafficstreemz_leads` | email, name, phone, source, utm_*, gdpr_consent |
| CryptoStreemz | `POST /capture/cryptostreemz` | 8097 | `public.cryptostreemz_leads` | email, name, phone, source, utm_*, gdpr_consent, crypto_interest |

### Shared Handler Codebase
- Parameterized by skin (endpoint, table, fields)
- CORS enabled for cross-origin forms
- Rate limiting (per IP)
- Validation: email format, required fields
- Async post-processing: email sequence trigger, CRM sync

### Database Schema (Per Skin Leads Table)
```sql
CREATE TABLE public.{skin}_leads (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    phone VARCHAR(50),
    source VARCHAR(100),  -- 'ght', 'fb_organic', 'safelist', 'referral'
    utm_source VARCHAR(100),
    utm_medium VARCHAR(100),
    utm_campaign VARCHAR(100),
    utm_content VARCHAR(100),
    utm_term VARCHAR(100),
    gdpr_consent BOOLEAN DEFAULT false,
    crypto_interest VARCHAR(50),  -- CS only: 'staking', 'lending', 'lightning', 'education'
    status VARCHAR(20) DEFAULT 'new',  -- new, nurturing, core_activated, crypto_layer, churned
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);
CREATE INDEX idx_{skin}_leads_email ON public.{skin}_leads(email);
CREATE INDEX idx_{skin}_leads_status ON public.{skin}_leads(status);
```

## Key Differentiator from OxusTech/OneTrade/NeoBank
| Aspect | MLM/Ponzi Schemes | This Architecture |
|--------|-------------------|-------------------|
| **Primary value prop** | "Earn 1% daily guaranteed" | "Learn to earn safely, keep 100% of skills" |
| **Revenue source** | New deposits | Real services + optional protocol yields |
| **User lock-in** | Breakage, vesting, withdrawal blocks | Skills transfer, instant withdrawals |
| **Social capital** | Exploited (recruit friends) | Protected (no recruitment pressure) |
| **Failure mode** | Collapse → everyone loses | Layer fails → pivot to next verified option |

## Implementation Checklist
- [ ] Deploy dedicated lead capture handlers (ports 8096, 8097)
- [ ] Create skin lead tables with indexes
- [ ] Build GHT → skin landing page flow
- [ ] Create Tagalog nurture sequences (3 emails each)
- [ ] Build Got Backup/GHT onboarding guides (Tagalog)
- [ ] Create crypto layer guides (Lido, Aave, Lightning) with warnings
- [ ] Set up weekly Tagalog Q&A schedule (Gina's team)
- [ ] Implement verification protocol for any new crypto layer
- [ ] Document all in CryptoStreemz SOUL.md and ops wiki

## Golden Rule
**If a layered opportunity fails the "Three No's Test," it never gets added — no exceptions.** The skin's reputation for safety is its primary asset.