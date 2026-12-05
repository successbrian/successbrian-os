# Email Platform MLM-Friendliness Audit — 2026-08-14

## Executive Summary

**All platforms reviewed are transactional email infrastructure or marketing email platforms. None are MLM-specific. MLM-friendliness depends entirely on compliance with AUP/ToS — NOT on platform design.**

## Platform-by-Platform Verdict

### ✅ ALLOWED — MLM-Friendly (No Explicit Ban)

| Platform | Type | MLM Status | Affiliate Program | Notes |
|----------|------|------------|-------------------|-------|
| **Systeme.io** | All-in-one (funnel + email + auto) | **✅ Explicitly MLM-friendly** | **60% lifetime recurring** | Primary partner for TrafficStreemz |
| **AWeber** | Email marketing | ✅ Historically MLM-friendly | 30% lifetime recurring | **BLOCKED** per Brian (competitor) |
| **GetResponse** | Email marketing | ✅ MLM-friendly | 33% lifetime recurring | **BLOCKED** per Brian (competitor) |

### ✅ ALLOWED — Technical Integration Only (No Affiliate)

| Platform | Type | MLM Status | Affiliate Program | Key Requirements |
|----------|------|------------|-------------------|------------------|
| **SendGrid** (Twilio) | Transactional/API | ✅ If compliant | ❌ None (partner program only) | Opt-in, bounces ≤5%, spam ≤0.08%, no purchased lists |
| **Mailgun** (Sinch) | Transactional/API | ✅ If compliant | ❌ None (partner program only) | Opt-in, bounces ≤5%, spam ≤0.08%, no purchased lists |

### ❌ BLOCKED — Anti-MLM or Competitor

| Platform | Type | MLM Status | Reason |
|----------|------|------------|--------|
| **Postmark** | Transactional | ❌ **BLOCKED** | Owned by ActiveCampaign (explicit anti-MLM) |
| **Amazon SES** | Transactional | ❌ **BLOCKED** | Per Brian: not MLM-friendly |
| **Mandrill** (Mailchimp) | Transactional | ❌ **BLOCKED** | Mailchimp explicitly bans MLM |
| **ActiveCampaign** | Email marketing | ❌ **BLOCKED** | Explicit anti-MLM/affiliate in ToS |
| **ConvertKit** | Email marketing | ⚠️ **CAUTION** | Creator-focused, not MLM-native |
| **GoHighLevel** | All-in-one | ❌ **BLOCKED** | Per Brian (competitor) |
| **ClickFunnels** | Funnel builder | ❌ **BLOCKED** | Per Brian (competitor) |

## Detailed AUP/ToS Analysis

### SendGrid (Twilio) — AUP Updated May 12, 2025
**No explicit MLM ban.** Prohibited activities focus on:
- Illegal activities, law violations
- Deceptive/fraudulent practices
- Falsification of identity/origin
- Service integrity violations (DoS, bypassing limits)
- Harmful code/bots, unauthorized access

**Requirements for MLM compliance:**
- Comply with all applicable laws (CAN-SPAM, CASL, GDPR, TCPA)
- **No purchased/rented/scraped lists** — "prohibited by law in most countries, absolutely prohibited"
- **Explicit consent required** — "only sent where permission has been expressly obtained... confirmed single or double opt-in"
- **Proof of consent must be available** on demand
- **Unsubscribe link required** in every marketing email
- **Sender identity must be clear** — accurate From/To/Reply-To fields
- **Sending metrics thresholds:** Bounces ≤5%, Unsubscribes ≤1.4%, Spam complaints ≤0.08%, Blocks <20%

### Mailgun (Sinch Email) — AUP Revised Jan 16, 2023
**No explicit MLM ban.** Prohibited activities focus on:
- Breach of applicable laws (including unsolicited commercial email laws)
- Activity "likely to be considered: (i) illegal, immoral, unethical, deceptive, scandalous, fraudulent, offensive and/or obscene"
- Activity damaging Sinch Email's reputation
- Activity "not likely to be consistent or in conflict with our Services... design, documentation, features and intent"

**Requirements for MLM compliance:**
- Comply with all applicable laws (CAN-SPAM, CASL, GDPR, etc.)
- **No purchased/rented/scraped lists** — "prohibited by law in most countries, absolutely prohibited"
- **Explicit consent required** — "confirmed single or double opt-in... unmarked by default checkbox"
- **Proof of consent must be provided** on demand for abuse complaints
- **Unsubscribe link required** in every marketing email
- **Sender identity must be clear** — accurate From/To/Reply-To, third-party domains validated
- **Sending metrics thresholds:** Bounces ≤5%, Unsubscribes ≤1.4% (or 1% if unsubs > clicks), Spam complaints ≤0.08%, Blocks <20%

### Postmark (ActiveCampaign) — **BLOCKED**
**Owner: ActiveCampaign** — Explicitly anti-MLM in their ToS:
- Prohibits "multi-level marketing, pyramid schemes, or affiliate marketing programs"
- Known to terminate accounts for MLM-related content
- Strict on "business opportunity" and "make money online" niches
- **Postmark inherits ActiveCampaign's legal infrastructure and restrictions**

### Amazon SES — **BLOCKED (per Brian)**
**Brian's directive:** "Not MLM-friendly" — do not use.

### Mandrill (Mailchimp) — **BLOCKED**
**Owner: Mailchimp** — Explicitly bans MLM in Acceptable Use Policy:
- "We don't allow... multi-level marketing businesses"
- Known to terminate MLM accounts
- Strict on "business opportunity" content

## ContactFlowCRM Integration Policy (Locked)

### ALLOWED INTEGRATIONS
| Integration | Type | Affiliate for Us? | Notes |
|-------------|------|-------------------|-------|
| **Systeme.io** | Full funnel + email platform | **60% lifetime recurring** | **Primary promoted partner** |
| **Custom SMTP** | User's own server | N/A | Paid TrafficStreemz members only |
| **SendGrid** | Transactional email API | ❌ None | Technical integration only |
| **Mailgun** | Transactional email API | ❌ None | Technical integration only |

### BLOCKED / NOT SUPPORTED
- AWeber, GetResponse, GoHighLevel, ClickFunnels (competitors)
- Postmark (ActiveCampaign-owned, anti-MLM)
- Amazon SES (not MLM-friendly per Brian)
- Mandrill/Mailchimp (anti-MLM)
- Any platform without verified MLM-friendly policy

### Systeme.io = ONLY Email Affiliate Partner
- **One promoted integration** with affiliate revenue (60% lifetime)
- **Three technical integrations** for users with existing infrastructure
- **No affiliate conflict** — Systeme.io doesn't compete with ContactFlowCRM (different layer)

## Compliance Guardrails for ContactFlowCRM

Build into email integration layer:
1. **Enforce double opt-in** on all forms
2. **Auto-insert unsubscribe links** in all marketing emails
3. **Validate sender domains** (DKIM, SPF, DMARC)
4. **Monitor bounce/complaint rates** per user (alert at 3% bounce, 0.05% spam)
5. **Auto-suspend users** who exceed thresholds (protect shared integration)
6. **Provide compliance training** in onboarding
7. **Log all sends** with consent metadata for audit trail

## Verification Log

| Platform | Date Verified | Method | Status |
|----------|---------------|--------|--------|
| Systeme.io | 2026-08-14 | Official affiliate page scrape | ✅ 60% lifetime confirmed |
| SendGrid | 2026-08-14 | Twilio AUP (May 2025) + ToS | ✅ No MLM ban |
| Mailgun | 2026-08-14 | Sinch AUP (Jan 2023) + ToS | ✅ No MLM ban |
| Postmark | 2026-08-14 | ActiveCampaign ownership + ToS | ❌ BLOCKED |
| Amazon SES | 2026-08-14 | Brian directive | ❌ BLOCKED |
| Mandrill | 2026-08-14 | Mailchimp AUP | ❌ BLOCKED |

## Action Items

- [ ] Document SendGrid/Mailgun integration specs for ContactFlowCRM
- [ ] Build compliance guardrails into email integration layer
- [ ] Create Systeme.io OAuth flow for ContactFlowCRM
- [ ] Add MLM compliance checklist to ContactFlowCRM onboarding