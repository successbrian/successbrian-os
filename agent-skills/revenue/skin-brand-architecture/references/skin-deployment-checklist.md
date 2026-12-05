# Skin Deployment Checklist — Step-by-Step for New Skin Launch

## Pre-Launch (Naming & Branding)

- [ ] **Name selected** — follows `[Niche Hook] + [Energy Word]` with "Streemz" DNA
- [ ] **Domain available** — clean .com (check: trafficstreemz.com, traffikstreemz.com, etc.)
- [ ] **Tagline drafted** — e.g., "Traffic in. Streams out."
- [ ] **Four income streams confirmed** — GotBackup, Oliabo, GottaHaveTraffic, Le-Vel (or variant)
- [ ] **Traffic source identified** — GottaHaveTraffic or alternative (commodity, swappable)
- [ ] **FLOW suite upsell path mapped** — ContactFlowCRM → BannerFlowMGR → SocialFlowMGR
- [ ] **Community cadence set** — 2x weekly Zoom, 2x/mo investing webinars
- [ ] **Price point locked** — $30/mo, no free tier

## Infrastructure Deployment

### 1. AnythingLLM Workspace
```bash
# Run this SQL against anything-llm server storage:
sqlite3 /home/successbrian/anything-llm/server/storage/anythingllm.db "
INSERT INTO workspaces (name, slug, vectorTag, openAiTemp, openAiHistory, 
  openAiPrompt, chatModel, topN, chatMode, chatProvider, agentModel, 
  agentProvider, queryRefusalResponse, vectorSearchMode)
VALUES ('SkinName', 'skinname', 'skinname', 0.7, 20, 
  'Skin description...', 'gpt-4o', 4, 'chat', 'openai', 'gpt-4o', 
  'openai', 'I cannot answer...', 'default');
"
```
- [ ] Verify workspace created: `sqlite3 ... "SELECT id, name, slug FROM workspaces WHERE slug='skinname';"`
- [ ] Add seed documents (overview, status, competitive intel)

### 2. PostgreSQL Table (blog_manager schema)
```bash
# Run against ecosystem_central DB:
psql -h localhost -U postgres -d ecosystem_central -f /path/to/skin-postgresql-table.sql
```
Template variables to replace:
- `skinname` → actual skin slug (e.g., `trafficstreemz`)
- `SkinName` → display name (e.g., `TrafficStreemz`)
- `SkinName_30` → membership tier identifier

- [ ] Verify table created: `\d blog_manager.skinname`
- [ ] Verify indexes created
- [ ] Test insert: `INSERT INTO blog_manager.skinname (email) VALUES ('test@example.com');`

### 3. Competitive Intelligence Document
- [ ] Research competitor (scrape, verify features — don't assume)
- [ ] Create document in ContactFlowCRM workspace (or relevant product workspace)
- [ ] Metadata tags:
```json
{
  "section": "competitor-[name]",
  "type": "competitive-intel",
  "product": "contactflowcrm",
  "competitor": "[Competitor Name]",
  "tags": ["competitor-analysis", "network-marketing", "crm", "positioning"]
}
```
- [ ] Pin document (`pinned: true`)

## Funnel Build

- [ ] **Landing page** — TrafficStreemz branded, converts cold traffic to opt-in
- [ ] **Thank you page** — delivers lead magnet, sets expectations
- [ ] **Email sequences** — nurture (5-7 emails), webinar promo, upgrade paths
- [ ] **Webinar registration pages** — 2x/mo crypto/forex
- [ ] **Zoom integration** — recurring meetings, calendar invites
- [ ] **UTM tracking** — source, medium, campaign, content, term on every link
- [ ] **Pixel/tracking** — Facebook, Google, custom events

## Traffic Integration

- [ ] **GottaHaveTraffic API/webhook** — clicks purchased → lead created in skin table
- [ ] **Click tracking** — purchased vs. delivered, funnel page views, opt-ins, conversions
- [ ] **Cost attribution** — cost per lead, cost per customer, ROI by traffic source
- [ ] **A/B testing framework** — headline, offer, page layout

## Stripe / Billing

- [ ] **Product created** — TrafficStreemz Monthly ($30/mo)
- [ ] **Subscription plan** — recurring, no trial, cancel anytime
- [ ] **Webhook endpoint** — subscription created, updated, cancelled
- [ ] **Customer portal** — self-serve billing management
- [ ] **Dunning flow** — failed payment retries, grace period, cancellation

## Launch Sequence

### Week 1: Soft Launch (Internal + Beta)
- [ ] Deploy to staging
- [ ] Internal team test: funnel, billing, Zoom, webinar, CRM sync
- [ ] Fix critical bugs
- [ ] Load test: 100 concurrent users

### Week 2: Beta Members (25-50)
- [ ] Invite list from TrafficStreemz waitlist / Oliabo leads
- [ ] Daily standups: feedback, bugs, conversion data
- [ ] Iterate onboarding flow

### Week 3: Public Launch
- [ ] Press release / announcement
- [ ] Affiliate / partner notification
- [ ] Paid traffic campaigns (GottaHaveTraffic + FB/IG if applicable)
- [ ] Daily metrics review: signups, funnel conversion, Zoom attendance, churn

### Week 4+: Optimize
- [ ] Weekly cohort analysis
- [ ] Funnel A/B tests
- [ ] Content calendar execution
- [ ] Referral program activation
- [ ] ContactFlowCRM upsell flow

## Ongoing Operations

### Daily
- [ ] Check funnel metrics (page views, opt-ins, conversions)
- [ ] Monitor Stripe: new subscriptions, failed payments, cancellations
- [ ] Zoom attendance tracking

### Weekly
- [ ] Cohort analysis: retention by signup week
- [ ] Traffic source ROI: cost per customer by source
- [ ] Content performance: webinar attendance, engagement
- [ ] Competitive intel update: any SAGA/other moves?

### Monthly
- [ ] Full funnel audit
- [ ] Pricing/packaging review
- [ ] Skin-to-FLOW upsell conversion rate
- [ ] Churn analysis + win-back campaigns
- [ ] Plan next skin (CryptoStreemz → AegeanVedaFlow → TrafficStreemz → next)

## Rollback Plan

If critical issue at launch:
1. **Pause Stripe subscriptions** — prevent new signups
2. **Redirect traffic** — maintenance page with email capture
3. **Communicate** — email beta members, transparency
4. **Fix** — targeted hotfix, not full rebuild
5. **Relaunch** — with beta validation first

## Contacts

- **Traffic source:** Jeremy Duncan (GottaHaveTraffic) — verify payouts, compliance
- **CRM:** ContactFlowCRM team — integration status
- **Billing:** Stripe dashboard + webhook logs
- **Community:** Zoom admin, webinar platform
- **Legal:** FTC compliance review (earnings disclaimers, income claims)

---

*Checklist version: 1.0 | Created: 2026-08-14 | For: skin-brand-architecture skill*