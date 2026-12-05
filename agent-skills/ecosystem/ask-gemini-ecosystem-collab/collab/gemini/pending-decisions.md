# Pending Decisions — Brian Go/No-Go

## Round 16 Decisions Needed

## Round 16 Decisions Needed (P0 - Critical)

### P0 — Critical (Blockers)
- [ ] **Telegram Bot Token:** Approve Pyrogram automation script to generate valid token via @BotFather, or authorize manual creation
- [ ] **Profile Consolidation:** Approve 8-profile roster (meghan-alpha, oliabo-lead, dealsdesk, mavity, workerbee-1/2/3, vera) with altair/lyra/real-estate-lead archived
- [ ] **Gamma SSH Forward:** Approve SSH port-forward binding Gamma:8000 → K11-Alpha:8080 via existing reverse tunnel
- [ ] **LiteLLM Proxy Deploy:** Approve LiteLLM/OpenRouter reverse proxy on VPS port 4000 with Nemotron Ultra primary routing
- [ ] **Outbound Sequence Launch:** Approve 7-day Fresno touch pattern (Day 1/2/4/5/7) for 1,000 regex-validated leads
- [ ] **WhatsApp Bridge Deploy:** Approve Evolution API deployment on VPS as sole ingestion channel for 14 days
- [ ] **Survival Watchdog Deploy:** Approve fleet_pulse.py 6hr cron with 3-tier escalation thresholds

### P0 — Critical (Blockers)
- [ ] **Telegram Bot Token:** Approve Pyrogram automation script to generate valid token via @BotFather, or authorize manual creation
- [ ] **Profile Consolidation:** Approve 8-profile roster (meghan-alpha, oliabo-lead, dealsdesk, mavity, workerbee-1/2/3, vera) with altair/lyra/real-estate-lead archived
- [ ] **Gamma SSH Forward:** Approve SSH port-forward binding Gamma:8000 → K11-Alpha:8080 via existing reverse tunnel

### P1 — High Impact
- [ ] **Model Routing:** Approve LiteLLM/OpenRouter routing chain with Nemotron Ultra primary, Kat-Coder for code, emergency Gamma fallback
- [ ] **WhatsApp Bridge:** Approve Evolution API deployment on VPS as sole ingestion channel for 14 days
- [ ] **Outbound Sequence:** Approve 7-day Fresno touch pattern (Day 1/2/4/5/7) for 1,000 regex-validated leads

### P2 — Medium
- [ ] **Gmail Ingestion:** Approve query filter `subject:(mlm OR affiliate OR downline OR 'got backup' OR 'join' OR 'network marketing' OR 'welcome to') -from:me` at 200 msgs/day/account
- [ ] **Trading Bot Kill-Switch:** Approve 14-day paper-trading validation on single crypto pair with MA Crossover, kill if Sharpe ≤0 or win rate ≤55%
- [ ] **Fridley MVP:** Approve Home Assistant + ESP32-S3 + mmWave sensor for office-only deployment

### P3 — Low / Defer
- [ ] Trading bot full scope (7 markets)
- [ ] Multi-room Fridley ambient stack
- [ ] Full content metrics dashboard (multi-panel)
- [ ] Gmail/Telegram/social ingestion bridges

## Decision Format
Each decision needs:
1. **Context** — Why now?
2. **Options** — What are the choices?
3. **Recommendation** — Altair's take
4. **Brian's Call** — Go/No-Go/Defer
## Round 20260913_100514 Decisions Needed

### P0 — Critical (Blockers)
- [ ] **Update gamma-worker.service REDIS_HOST**: Change from 100.118.196.66 (Node Zero) to localhost/127.0.0.1 to remove unnecessary SSH hop for Gamma→Alpha worker connectivity
- [ ] **Create PostgreSQL performance indexes**: Implement suggested indexes on people_unified.people for enrichment workflows (pending_enrichment, geo_occupation, source_msv_date, extra_data_path, extra_skill_category)
- [ ] **Adopt shared-service classification framework**: Implement decision matrix for determining which goals should have initiative_id=NULL (shared services) vs domain initiatives

### P1 — High Impact
- [ ] **Implement blocker priority view**: Create v_blocker_priority CTE to automatically surface and prioritize unblocking work based on blast radius analysis
- [ ] **Adopt dependency-stratified migration sequencing**: Migrate goals from initiative 15 to domain initiatives using phased approach: Shared Infrastructure → Domain Anchor Roots → Transitive Execution Nodes
- [ ] **Add heuristic suggestion trigger**: Implement PL/pgSQL function to auto-suggest initiative_id based on goal title/tags when NULL
- [ ] **Create cross_initiative_dependencies table**: Establish schema for tracking dependencies that cross initiative boundaries (e.g., Operations goal feeding Network Marketing goal)

### P2 — Medium
- [ ] **Track four success metrics**: Monitor Initiative 15 Evacuation Rate, Graph Cycle Count & Orphan Rate, Blocker Resolution Velocity, and End-to-End Revenue Lineage Coverage to declare reorganization complete
