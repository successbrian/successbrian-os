# Fractional AI Consulting — Initiative 29 Pattern

**Origin:** Brian asked "Is FDE basically the type of consulting I was hoping to get into?" — FDE is an EMPLOYEE role (Palantir, Anthropic, Databricks, Scale AI). What he wants is INDEPENDENT AI IMPLEMENTATION CONSULTING.

## Initiative 29: Fractional AI Consulting

| Field | Value |
|-------|-------|
| **Type** | finite (12-month target) |
| **Status** | active |
| **Priority** | high |
| **Lead Agent** | altair |
| **Budget** | $5,000/month (services) + $6,500 blockers = $11,500/mo total |
| **Target Date** | 12 months |
| **Graph Node** | 81 (revenue_stream) |

## 24 Goals → 64 Tasks — Full Business Pipeline

| Phase | Goals | Tasks | Focus |
|-------|-------|-------|-------|
| **FDE Career** | 1688 | 5 | Skill gap, GitHub portfolio, AWS cert, interview prep, revenue model |
| **Package SBOS** | 1691 | 6 | 5 consulting packages from SBOS modules + master proposal template |
| **Pilot Acquisition** | 1692 | 4 | Target list 200 SMBs, 50/month outreach, 3 pilots, tracking |
| **Retainer Model** | 1693 | 3 | 3 tiers ($2K/$5K/$8K), conversion playbook, operations |
| **Productize** | 1694 | 4 | Open-source 2 modules, SaaS enrichment API, content marketing |
| **Financial Model** | 1695 | 2 | 3-path comparison, Month 12 decision framework |
| **Lead Gen** | 1698-1699 | 6 | Target account list (200), enrichment pipeline (MSV→Holehe→Social→Vera→Scoring) |
| **Outreach** | 1700-1702 | 7 | Email 50/mo (5-touch), LinkedIn daily, Referral partners (20 sources) |
| **Discovery** | 1703-1704 | 4 | BANT + AI readiness calls, technical scoping sessions |
| **Proposals** | 1705-1707 | 5 | Automated builder (4hr SLA), negotiation playbook, MSA/SOW templates |
| **Delivery** | 1708-1709 | 6 | Sprint cadence, QA checklist, demos, retrospectives, case studies |
| **Retention** | 1710-1711 | 4 | 75% pilot→retainer, 90% renewal, health scorecards, QBRs |
| **Content-Led** | 1712-1713 | 4 | Weekly technical blog, open source lead magnets (HN/Reddit) |
| **Pipeline** | 1714-1715 | 4 | CRM dashboard, revenue attribution (CAC <$2K, LTV >$50K) |

## 5 Consulting Packages (from SBOS Modules)

| Package | Description | Pilot Price | Retainer |
|---------|-------------|-------------|----------|
| **1. Local-First AI Agent Fleet** | Deploy 5-16 agent fleet on client infra (hardware, models, orchestration, monitoring) | $10K-$20K | $5K-$8K/mo |
| **2. RAG/Enrichment Pipeline** | Multi-source enrichment (MSV, Holehe, Social, Vera) + RAG build | $8K-$15K | $3K-$5K/mo |
| **3. Webhook/Integration Gateway** | Universal webhook ingress (HMAC, routing, n8n dispatch, A2A) | $10K-$18K | $4K-$6K/mo |
| **4. Hardware/Inference Optimization** | Model quantization, hardware selection, GPU/CPU balancing, cost-per-inference | $5K-$12K | $2K-$4K/mo |
| **5. Content/SEO Automation** | Keyword research (SearXNG), content generation, publishing, revenue attribution | $5K-$10K | $2K-$3K/mo |

## Pricing Tiers

| Tier | Pilot | Retainer |
|------|-------|----------|
| **Pilot** | $5K-$15K (4-6 weeks) | N/A |
| **Project** | $15K-$50K (8-12 weeks) | N/A |
| **Retainer Tier 1** | N/A | $2K/mo — Monitoring (health checks, alerting, monthly report) |
| **Retainer Tier 2** | N/A | $5K/mo — Tier 1 + model updates, dependency upgrades, 4hr response SLA |
| **Retainer Tier 3** | N/A | $8K/mo — Tier 2 + new features, quarterly planning, dedicated Slack |

## Revenue Trajectory

| Milestone | Target |
|-----------|--------|
| **Month 3** | 3 pilots @ $5K-$15K = $15K-$45K |
| **Month 6** | 3-5 retainers @ $3K-$8K = $10K-$25K/mo recurring |
| **Month 12** | **Decision point** — scale consulting / double-down SBOS / FDE employee |

## 5 Financial Blockers ($11,500 total)

| Blocker | Cost | Checkbook | Status |
|---------|------|-----------|--------|
| Legal entity, insurance, contracts | $2,000 | hardware_ecosystem | unfunded |
| Website, portfolio, case studies | $1,500 | content_audience | unfunded |
| Client onsite travel (3 trips) | $3,000 | hardware_ecosystem | unfunded |
| AWS Solutions Architect cert | $500 | hardware_ecosystem | unfunded |
| (Buffer for additional) | $4,500 | various | unfunded |

## Money Flow Integration

```sql
-- System
INSERT INTO money_flow_systems (system_key, name, target_monthly_revenue, status, owner_agent)
VALUES ('fractional_consulting', 'Fractional AI Consulting', 15000, 'building', 'altair');

-- Stream Groups
INSERT INTO money_flow_stream_groups (group_key, system_key, name, description, target_monthly_revenue) VALUES
  ('consulting_pilots', 'fractional_consulting', 'Pilot Revenue', 'One-time pilot project revenue', 15000),
  ('consulting_retainers', 'fractional_consulting', 'Retainer Revenue', 'Monthly recurring retainer revenue', 20000),
  ('consulting_saas', 'fractional_consulting', 'SaaS Product Revenue', 'Open-source lead gen + SaaS wrapper MRR', 5000);

-- Stream Budgets
INSERT INTO stream_budgets (system_key, stream_group, monthly_budget, alert_threshold_pct, hard_limit) VALUES
  ('fractional_consulting', 'pilot_revenue', 2000, 80, true),
  ('fractional_consulting', 'recurring_revenue', 3000, 80, true),
  ('fractional_consulting', 'product_revenue', 1000, 80, false);

-- Revenue Gates
INSERT INTO money_flow_gates (gate_key, gate_name, gate_type, threshold, current_value, unit, status, source_query) VALUES
  ('consulting_pilot_gate', 'Pilot Revenue Gate', 'revenue', 15000, 0, 'USD', 'open', 'SELECT SUM(amount) FROM money_flow WHERE stream_name = \'consulting_pilots\' AND created_at > NOW() - INTERVAL \'3 months\''),
  ('consulting_retainer_gate', 'Retainer Revenue Gate', 'revenue', 10000, 0, 'USD', 'open', 'SELECT SUM(amount) FROM money_flow WHERE stream_name = \'consulting_retainers\' AND created_at > NOW() - INTERVAL \'1 month\'');
```

## Graph Integration

**Node:** 81 — `Fractional AI Consulting` (kind: `revenue_stream`)

**Edges (8):**
```
81 → Revenue (feeds, 0.9)
Operations → 81 (feeds, 0.8)
DealsDesk → 81 (monetizes, 0.9)
Infra Builds → 81 (feeds, 0.8)
Blogging → 81 (feeds, 0.7)
Email Outreach → 81 (feeds, 0.7)
AI Appliance Stack → 81 (monetizes, 0.8)
Content & Audience → 81 (feeds, 0.7)
```

## Key Pattern: SBOS Modules = Consulting Portfolio

Every agent, pipeline, integration built = case study. The gap is packaging, sales motion, pricing.

**Next Actions (when ready):**
1. Start 1691 tasks: Define 5 consulting packages with pricing
2. Start 1692: Build target list of 200 SMBs
3. Fund blockers from checkbooks
4. Run financial model (1695) for Month 12 decision

## Differences from FDE Employee

| FDE Employee | Fractional AI Consulting |
|--------------|-------------------------|
| Company's clients | **Your clients** |
| Salary + equity (capped) | **100% revenue minus overhead** |
| Company sells | **You sell** |
| Company schedule | **Your schedule** |
| Company equity (lottery) | **Your business equity (100%)** |
| Build someone else's asset | **Build YOUR asset** |