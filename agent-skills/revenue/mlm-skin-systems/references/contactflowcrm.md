# ContactFlowCRM (Vibe-Coded SaaS — Brian's IP)

**Created:** 2026-08-23  
**Status:** IN DEVELOPMENT — June 1 target passed, re-establishing launch timeline

---

## Overview

ContactFlowCRM is a **vibe-coded SaaS CRM platform** — one of two flagship products alongside CryptoStreemz. Owned entirely by Brian Lathe. Runs on his infrastructure; he owns the code.

**Target Audience:** Network marketers, affiliate teams, direct sales organizations
**Key Differentiator:** CRM designed for MLM/network marketing workflows (lead capture, pipeline, video summarization, team duplication, compliance)

---

## Agent: `contactflowcrm` (Hermes profile created, port 18086)

**Role:** Product Manager — coordinates 3 specialist agents

| Specialist | Focus |
|------------|-------|
| **Coder** | Backend, frontend, database, API |
| **QA** | Automated + manual testing, regression suites |
| **Marketing Researcher** | Positioning, launch materials, competitive intel |

**Chain:** Developer (Brian) → **ContactFlowCRM Manager** → 3 Specialists

**Decision Threshold:** 60% (your call), 70% + AnythingLLM check (Developer), 90% (Meghan)

---

## Shared Trial Provisioning Engine (Core IP)

**Used by:** TrafficStreemz + CryptoStreemz agents

### PostgreSQL Tables (7 tables in `ecosystem_central`)

| Table | Purpose |
|-------|---------|
| `cfcrm_accounts` | Core account (user_id, system, email, plan, status) |
| `cfcrm_trials` | Trial state machine (started_at, ends_at, trial_status, conversion_tier) |
| `cfcrm_lead_pages` | Personal lead capture pages (url, funnel_template, leads_captured) |
| `cfcrm_video_summaries` | Video processing queue (video_url, status, report_markdown, monthly_quota_used) |
| `cfcrm_pipelines` | Pipeline stages per user (contact_id, stage, tags, owner_agent) |
| `cfcrm_team_tracking` | Downline/duplication view (downline_user_id, relationship, metrics_json) |
| `cfcrm_compliance` | Compliance reports (report_type, status, findings_json, severity) |

### N8N Workflow Interface

```yaml
Workflow: provision_cfcrm_trial
Input:
  system: "trafficstreemz" | "cryptostreemz"
  user_id: integer
  email: string
  prerequisite_details: JSONB (e.g., {ght: true, gotbackup: true})
Output:
  cfcrm_account_id: integer
  lead_capture_page_url: string
  trial_ends_at: timestamp (90 days)
  video_summary_quota: 25/month
```

**Called by:** Both TrafficStreemz and CryptoStreemz agents via webhook/DB trigger

---

## Core Features to Deliver

| Feature | Priority | Description |
|---------|----------|-------------|
| Lead capture page generator | P0 | Subdomain + funnel template, UTM tracking |
| Pipeline management | P0 | Kanban + stages (New → Contacted → Presented → Closed) |
| CRM video summarization | P0 | 25/mo → transcript → LLM → structured report |
| Team duplication tracking | P1 | Downline view, metrics rollup |
| Compliance reporting | P1 | Income claims, testimonials, recruiting, data privacy |
| 90-day trial state machine | P0 | Active → Expired/Converted/Cancelled + cron expiry |
| Webinar calendar + recordings | P1 | Zoom integration, recording library |
| Mobile-responsive UI | P1 | Works on phone (critical for MLM users) |

---

## Integration Points

| System | Prerequisite | CFCRM Trial Trigger |
|--------|--------------|---------------------|
| **TrafficStreemz** | GHT ($25-125) + GotBackup ($10) | On both verified active |
| **CryptoStreemz** | **None** (true freemium) | On free tier signup |

---

## Postgres Schema Details

```sql
-- Core account (shared across both systems)
cfcrm_accounts:
  id, user_id, system, email, plan, status, created_at, updated_at
  UNIQUE(user_id, system)

-- Trial state machine
cfcrm_trials:
  id, account_id, trial_status, started_at, ends_at, converted_at, 
  conversion_tier, prerequisites_met, prerequisite_details

-- Personal funnel
cfcrm_lead_pages:
  id, account_id, url, funnel_template, utm_params, subdomain,
  custom_domain, status, leads_captured

-- Video processing queue
cfcrm_video_summaries:
  id, account_id, video_url, video_title, status, report_markdown,
  monthly_quota_used, queued_at, completed_at

-- Pipeline (per-user)
cfcrm_pipelines:
  id, account_id, contact_id, external_contact_id, contact_name,
  stage, tags, owner_agent, source_system, next_action_at

-- Team duplication
cfcrm_team_tracking:
  id, account_id, downline_user_id, relationship, level,
  metrics_json, status

-- Compliance
cfcrm_compliance:
  id, account_id, report_type, status, findings_json,
  severity, reviewer_agent, reviewed_at
```

---

## Reporting Chain

- **Owner:** Meghan (CEO orchestration)
- **Developer:** Brian (high-impact decisions)
- **Integrations:** TrafficStreemz agent, CryptoStreemz agent
- **Infra:** Altair (DB, cron, gateway)
- **A2A Hub:** http://100.118.196.66:18087
- **Agent ID:** contactflowcrm

---

## Build Checklist

### Phase 1: Core Platform
- [ ] User auth + account management
- [ ] Trial state machine (90-day cron expiry)
- [ ] Lead capture page generator (subdomain + template)
- [ ] Pipeline CRUD + stages + drag-drop

### Phase 2: Differentiators
- [ ] Video summarization pipeline (upload → queue → transcript → LLM → report)
- [ ] 25/month quota enforcement
- [ ] Team duplication view (downline metrics rollup)
- [ ] Compliance report templates

### Phase 3: Integrations
- [ ] Webinar calendar + Zoom + recording storage
- [ ] Email sequence engine (90-day drip)
- [ ] Conversion page + payment integration
- [ ] A/B test framework for lead pages

### Phase 4: Scale
- [ ] Mobile app / PWA
- [ ] API for third-party integrations
- [ ] White-label skin support (for CryptoStreemz skins)

---

## Launch Readiness Criteria

| Criterion | Target |
|-----------|--------|
| Trial provisioning < 30 seconds | P0 |
| Video summarization < 5 min/video | P0 |
| 99.9% uptime during trial period | P0 |
| Mobile lead capture page conversion ≥ 15% | P1 |
| Trial → Paid conversion ≥ 40% | P1 |

---

## Key Principle

> **The trial engine is sacred.** TrafficStreemz and CryptoStreemz depend on it. Zero downtime. Weekly demo to Meghan showing working software.