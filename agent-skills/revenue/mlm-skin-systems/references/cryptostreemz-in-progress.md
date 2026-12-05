# CryptoStreemz Skin Marketing System — In Progress

**Created:** 2026-08-23  
**Status:** DESIGN PHASE — Core differentiation: TRUE FREEMIUM (no prerequisites)

---

## The Offer: "CryptoStreemz — Free to Start"

### Entry Requirements:
**NONE.** Completely free to join. True freemium model.

### What They Get FREE:
| Benefit | Details |
|---------|---------|
| **CryptoStreemz Affiliate Account** | Referral link, tracking, commissions |
| **ContactFlowCRM 90-Day Trial** | Same trial engine as TrafficStreemz |
| **Lead Capture Page** | Personal `cryptostreemz.com/u/{username}` |
| **CRM Video Summarization** | 25 videos/month → searchable reports |
| **Crypto/Forex Webinars** | 2x monthly live + recordings |

---

## Paid Skin Tiers (The Revenue Engine)

| Tier | Setup Fee | Monthly License | Target Audience |
|------|-----------|-----------------|-----------------|
| **Starter Skin** | $2,500 | $297/mo | New team leaders (< 50 downline) |
| **Pro Skin** | $3,500 | $397/mo | Established leaders (50-500 downline) |
| **Enterprise Skin** | $5,000 | $497/mo | Large organizations (500+ downline) |
| **White-Label Core API** | — | $997/mo | Agencies / dev teams building custom |

### Volume Discounts:
- 10+ skins: 20% off monthly
- 25+ skins: 35% off monthly
- 50+ skins: Custom enterprise pricing

---

## Income Streams

| Stream | Type | Target |
|--------|------|--------|
| `cryptostreemz_affiliate` | Recurring | Free tier referrals → commissions |
| `cryptostreemz_subscription` | Recurring | Skin monthly licenses (MRR) |
| `cryptostreemz_skin_licensing` | Recurring | White-label core API |
| `cryptostreemz_setup_fees` | One-time | Skin onboarding fees |

---

## Shared Components with TrafficStreemz

**Uses SAME CFCRM Trial Provisioning Engine:**
- `cfcrm_accounts`, `cfcrm_trials`, `cfcrm_lead_pages`, `cfcrm_video_summaries`, `cfcrm_pipelines`, `cfcrm_team_tracking`, `cfcrm_compliance`
- N8N workflow: `provision_cfcrm_trial('cryptostreemz', user_id)`

**Differences from TrafficStreemz:**
| Aspect | TrafficStreemz | CryptoStreemz |
|--------|----------------|---------------|
| Prerequisites | GHT ($25-125) + GotBackup ($10) | **NONE** |
| Free Trial | ContactFlowCRM only (gated) | **Full platform + CFCRM trial** |
| Core Product | Traffic system membership | Skin marketing system |
| Target | Affiliates wanting traffic | MLM leaders wanting branded platform |
| Post-Trial | $30/mo subscription | Paid skin OR stay free (affiliate) |

---

## Skin Onboarding Workflow (14-Day SLA)

```
Day 0: Agreement signed → Onboarding starts
Day 1-2: Branding kit collected (logo, colors, domain, copy)
Day 3-5: Funnel template configured + compliance review
Day 6-8: Lead capture page + CRM provisioned
Day 9-11: Video summarization pipeline connected
Day 12-13: Webinar calendar + Zoom integration
Day 14: Go-live + first monthly billing cycle starts
```

### Compliance Checklist (every skin):
- [ ] FTC earnings disclaimer
- [ ] No "guaranteed income" language
- [ ] Clear cancellation policy
- [ ] Data privacy (GDPR/CCPA)
- [ ] Terms of service + privacy policy

---

## Agent: `cryptostreemz` (Hermes profile created, port 18088)

**Responsibilities:**
1. Acquire skin customers (outbound to crypto/MLM leaders)
2. Onboard in 14-day SLA
3. Retain (monthly check-ins, feature updates, compliance)
4. Expand (skin marketplace: leaders resell to downline, 10% override)
5. Report weekly to Meghan: pipeline, active skins, MRR, churn

---

## Postgres Tables (Skin-Specific)

| Table | Purpose |
|-------|---------|
| `skins` | Skin definitions (tier, branding, domain, status) |
| `skin_customers` | Customer accounts linked to skins |
| `skin_billing` | Setup fees, monthly licenses, invoices, payments |
| `skin_marketplace` | Downline resell tracking (override commissions) |

---

## N8N Workflows Needed

| Workflow | Trigger | Key Steps |
|----------|---------|-----------|
| `cryptostreemz_skin_onboarding` | New skin agreement | Branding → funnel → compliance → launch |
| `cryptostreemz_skin_billing` | Monthly cron | Invoice generation → payment → provisioning |
| `cryptostreemz_affiliate_tracking` | Referral event | Commission calc → payout queue |
| `cryptostreemz_cfcrm_trial_provision` | Free tier signup | Call shared CFCRM trial engine |

---

## Hook Strategy (Retention)

| Hook | What They Build | Loss Aversion Lever |
|------|-----------------|---------------------|
| **Branded Platform** | Their own branded membership site | "Your brand, your domain, your members" |
| **Lead Capture Page** | Personal funnel + leads | "Your leads stay. Your page stays." |
| **CRM Pipeline** | Organized contacts, staged deals | "Don't lose your follow-up rhythm" |
| **Video Library** | Searchable training reports | "Your knowledge base, built for you" |
| **Team Dashboard** | Downline tracking, duplication view | "Your team visibility. Keep it." |
| **Affiliate Commissions** | Recurring referral income | "Your passive income stream" |