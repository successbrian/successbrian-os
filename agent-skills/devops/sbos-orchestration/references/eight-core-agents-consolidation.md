# Eight Core Agents Consolidation — Sep 13, 2026

## The Consolidation Journey

### Phase 1: Morning (31 → 5 Goals)
- Created 31 individual agent goals (83-113)
- Consolidated to 5 core workers (130-134)
- 17 goals cancelled

### Phase 2: Afternoon (5 Workers → 8 Core Agents)
- Recognized that some agents need to remain as specialized Hermes agents due to unique runtime requirements or interaction patterns
- Evolved to 8 core agents with 5 specialized workers + 3 interactive agents
- 3 more goals created (163, 168, and others)

## Final Architecture: 8 Core Agents

| Agent | Goal ID | Purpose | Owner | Initiative |
|-------|---------|---------|-------|------------|
| **1. Orchestrator** | 130 | Discovery + revenue scoring + routing | altair | #14 (Operations) |
| **2. Executor** | 131 | SSH/sudo fixes, Proxmox, Ansible | altair | #14 (Operations) |
| **3. Content Suite** | 132 | SEO, Social, Video, Newsletter, Podcast, Community | altair | #14 (Operations) |
| **4. Knowledge Curator** | 133 | Intel ingestion, contradiction resolution, freshness | librarian | #14 (Operations) |
| **5. Revenue Suite** | 134 | Pipeline monitor, Affiliate/JV, CRM | meghan-alpha | #14 (Operations) |
| **6. Altair (keep)** | 83, 90, 100 | Sr VP - Interactive + cron | altair | #13, #12 |
| **7. Meghan CEO (keep)** | 91, 134, 109 | Revenue decisions, KiloCode daemon | meghan-alpha | #14 |
| **8. DealsDesk (keep)** | 95, 96 | Hardware deal hunting, 24/7 | dealsdesk | #12 |
| **9. Oliabo (keep)** | 163 | MLM lead management (13 profiles → 1) | oliabo-lead | #13 |

## Consolidation Steps

### Week 1: Kill Zombies
- Kill 31 zombie profiles (dead-mlm, muncheye, analytics, etc.)
- Kill 4 zombie services (openclaw-gateway, 3 other --replace gateways)
- Merge Oliabo (13 profiles → 1 agent)
- Merge enrichment (4 profiles → 1 pipeline)
- Save ~5GB RAM

### Week 2: Build Content Suite
- SEO engine
- Social adapters (5 platforms)
- Video pipeline
- Newsletter engine
- Podcast tool
- Community bot

### Week 3: Build Revenue Suite
- Pipeline monitor
- Affiliate/JV tracker
- Contact CRM
- Outreach scheduler

### Week 4: Build Infra Worker
- SSH executor
- Proxmox provisioner
- Ansible runner
- Gateway health
- Model optimizer

## Intelligence Growth Mechanism

Each agent has an explicit hourly intelligence growth loop:

| Agent | Intelligence Growth |
|-------|-------------------|
| Orchestrator | Track finding→revenue correlation; auto-adjust scoring weights |
| Executor | Build fix-pattern library (issue pattern → fix → success/failure) |
| Content Suite | Track engagement per topic/platform; auto-optimize content mix |
| Knowledge Curator | Build entity graph; track source reliability |
| Revenue Suite | Correlate pipeline events with actions; predict revenue |
| Altair | Learn from ecosystem patterns; refine strategic decisions |
| Meghan | Track revenue prediction accuracy; optimize alert thresholds |
| DealsDesk | Improve grading accuracy; expand deal sources |
| Oliabo | Track downline health; optimize retention strategies |

## Architecture Flow

```
Event (Redis pub/sub) → ORCHESTRATOR (scores + routes) 
    ├─> EXECUTOR (fixes: SSH, Proxmox, Ansible, verifies)
    ├─> CONTENT SUITE (produces: SEO, Social, Video, Newsletter, Podcast, Community)
    ├─> KNOWLEDGE CURATOR (ingests, resolves, freshens, syncs)
    └─> REVENUE SUITE (monitors, tracks affiliates, manages CRM, predicts)
    
    ↑
    │
    ┌─────────────────────────────────────────────────────┐
    │        SPECIALIZED AGENTS (Altair, Meghan, DealsDesk, Oliabo Lead)     │
    │        • Interactive decisions & manual oversight               │
    │        • Critical path escalations & spending approvals         │
    │        • High-touch relationship management                     │
    └─────────────────────────────────────────────────────┘
```

## Escalation Flow

```
All agents → Altair (≥90% confidence) → Altair decisions
Revenue Suite → Meghan (critical) → Meghan decisions
Brian only for spending approvals
```