# Five Core Workers Consolidation — Sep 13, 2026

## Background
Session created 31 individual agent goals (83-113) covering every capability. Then recognized **agentic sprawl** and consolidated to 5 core workers (130-134).

## Consolidation Map

| Original Goals (Cancelled) | Consolidated Into |
|----------------------------|-------------------|
| 83 Revenue-Aware Tier Assignment | → Orchestrator (130) |
| 90 Fixer/DevOps Execution | → Executor (131) |
| 93 Content Production | → Content Suite (132) |
| 102 Social Media Strategy | → Content Suite (132) |
| 103 SEO Research & Topic Discovery | → Content Suite (132) |
| 104 Video Content Production | → Content Suite (132) |
| 105 AnythingLLM Cleanup | → Knowledge Curator (133) |
| 106 Librarian Knowledge Curator | → Knowledge Curator (133) |
| 107 Contact Relationship Manager | → Revenue Suite (134) |
| 108 Podcast/Guest Booking | → Content Suite (132) |
| 109 Email Newsletter Producer | → Content Suite (132) |
| 110 Community/Discord Manager | → Content Suite (132) |
| 95 Deal Sourcing & Grading | → Executor (131) capability |
| 96 Infrastructure Provisioning | → Executor (131) capability |
| 97 A2A Gateway Health | → Orchestrator (130) monitoring |
| 98 MLM Downline Growth | → Revenue Suite (134) capability |
| 99 Compliance/Legal Watchdog | → Knowledge Curator (133) capability |
| 100 Model Fleet Optimizer | → Orchestrator (130) capability |
| 91 Revenue Pipeline Monitor | → Revenue Suite (134) |
| 94 Affiliate/JV Relationship | → Revenue Suite (134) |
| 92 Lead Enrichment Orchestrator | → Orchestrator (130) routing |

## Key Principle
**If creating >7 worker goals, STOP and consolidate.**

The anti-sprawl rule: 5 workers with clear boundaries > 15+ scattered agents with unclear ownership.

## Intelligence Growth Mechanism (All 5 Workers)

Each worker has an explicit hourly intelligence growth loop:

| Worker | Growth Loop |
|--------|-------------|
| Orchestrator | Track finding→revenue correlation; auto-adjust scoring weights; track routing accuracy |
| Executor | Build fix-pattern library (issue pattern → fix → success/failure); auto-suggest for recurrences |
| Content Suite | Track engagement per topic/platform; auto-optimize content mix; learn traffic/revenue drivers |
| Knowledge Curator | Build entity graph; track source reliability; auto-update skills from verified findings |
| Revenue Suite | Correlate pipeline events with actions; predict revenue from leading indicators; optimize outreach timing |

## Architecture Flow

```
Event (Redis pub/sub) → ORCHESTRATOR (scores + routes) 
    ├─> EXECUTOR (fixes: SSH, Proxmox, Ansible, verifies)
    ├─> CONTENT SUITE (produces: SEO, Social, Video, Newsletter, Podcast, Community)
    ├─> KNOWLEDGE CURATOR (ingests, resolves, freshens, syncs)
    └─> REVENUE SUITE (monitors, tracks affiliates, manages CRM, predicts)
```

## Escalation Policy
- All route to Altair at ≥90% confidence
- Revenue Suite critical alerts → Meghan-alpha
- Brian only for spending decisions

## Session Artifacts
- Goals created: 130-134 (5 goals, 15 projects, 45 tasks)
- Issues filed: ORCH-001 through REVENUE-001 (5 issues)
- Goals cancelled: 17 individual agent goals (93-110)
- Second brain entry: #339 (topic: five-core-workers)