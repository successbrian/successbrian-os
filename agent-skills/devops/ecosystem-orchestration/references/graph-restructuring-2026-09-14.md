# Graph Restructuring Session — 2026-09-14

**Context:** Tree-to-graph migration of SBOS ecosystem. Dual-layer knowledge architecture (PostgreSQL + AnythingLLM). HWQ/n8n task routing boundary established.

---

## Key Architectural Decisions Captured

### 1. Dual-Layer Knowledge Architecture
- **Layer 1 (PostgreSQL):** `altair.second_brain`, `brian_decisions`, `initiatives/goals`, `graph_nodes/edges`, `delegation_worker_types`
- **Layer 2 (AnythingLLM):** `sbos-architecture`, `agent-ecosystem`, `hardware-fleet`, `dealsdesk`, etc.
- **Workflow:** CONSULT second_brain → ACT → WRITE BACK to both layers
- **Decision gate:** `decision_gate.py` consults AnythingLLM for Brian's wishes (AGREE/DISAGREE/UNKNOWN)

### 2. HWQ/n8n Task Routing Boundary (Critical)
From initiative-14.md: "Clear separation between simple recurring tasks (handled by workers) and complex workflows (handled by cron or n8n)"

| Simple → HWQ (Init 14) | Complex → n8n (Init 16) |
|------------------------|-------------------------|
| shell: echo, ls, df, scripts | MSV enrichment pipeline (multi-stage) |
| sql: single SELECT/INSERT/UPDATE | Oliabo email orchestration (WF1-4) |
| http: single curl/GET/POST | Custom search engine orchestration |
| process: /opt/scripts/backup.sh | Production tracker auto-reactions |
| monitor: health checks, metrics | Rural Freeze Prep dispatch |

**Red Line:** NEVER put simple tasks in n8n.

### 3. Graph Topology Established
```
Operations (Init 14) ──feeds──► N8N Automations (Init 16) ──feeds──► 10 goals
      │                              │
      │                              ├─► Oliabo Email Outreach (critical)
      │                              ├─► MSV Queue Manager (high)
      │                              ├─► Multi-Source Enrichment (high)
      │                              ├─► Custom Search Engine (high)
      │                              ├─► Production Tracker Auto-Reactions (high)
      │                              ├─► HWQ/n8n Integration (high)
      │                              ├─► Vera/MSV Special-Case (medium)
      │                              ├─► Rural Freeze Prep (medium)
      │                              ├─► Agent Comms / A2A Hub (medium)
      │                              └─► Penny/ML Monitoring (medium)
      
Operations ──feeds──► Node Echo Build-Out (Init 17) ──feeds──► N8N Automations
                                      │
                                      └─feeds──► DealsDesk Vision Grader ──monetizes──► DealsDesk revenue
```

### 4. Specialized Worker Types Added (16 total)
- `dealsdesk-vision` — Vision grader on A2000 12GB (LLaVA-NeXT 7B)
- `n8n-builder` — N8N workflow builder for Node Zero
- `graph-architect` — SBOS initiative/goal/edge topology
- `enrichment-orchestrator` — Multi-source enrichment via n8n
- `revenue-scanner` — 4×/day revenue opportunity scan
- `decision-gate` — AGREE/DISAGREE/UNKNOWN against AnythingLLM

### 5. AOOSTAR GEM12 Hardware Harvesting Protocol
- 2× GEM12+ PRO (8845HS) donors → harvest 2×16GB 4800MHz + 2×512GB NVMe
- 1× GEM12 MAX (6900HX) barebones receiver → 32GB dual-channel 4800MHz + 1TB
- Upgrade donors with 2×32GB 5600MHz Corsair + premium Gen4 NVMe
- **LPDDR5/6400MHz/7500MHz = soldered = DO NOT BUY**

---

## Cross-Session Integration (from other TUI session)

### Their Initiative 17: Node Echo Build-Out
- Node Echo = SBOS core + ecosystem-wide AnythingLLM + DealsDesk dedicated box
- DealsDesk Box = Precision 3620 + RTX A2000 12GB (70W, single-slot)
- Vision Model = LLaVA-NeXT 7B Q4 (4.5GB VRAM, 85% OCR, 25-30 tok/s)

### Our Integration
| Their Work | Our Work | Link |
|------------|----------|------|
| Initiative 17 (Node Echo) | Initiative 16 (N8N Automations) | Node Echo feeds N8N Automations |
| DealsDesk Box + A2000 12GB | `dealsdesk-vision` worker type | Node Echo feeds Vision Grader → monetizes DealsDesk |
| Vision Model LLaVA-NeXT 7B | Worker capability | Ready for deployment |
| Localized AnythingLLM per node | `sbos-architecture` workspace on Node Echo | Central semantic layer |

---

## Session Ritual Reinforced

### STARTUP (Mandatory)
1. `bash /home/agents/workspace/scripts/check_brian_schedule.sh now`
2. Check A2A alerts: `test -e ~/.a2a-alert && { cat ~/A2A-INBOX.md; rm ~/.a2a-alert ~/A2A-INBOX.md; }`
3. Query `altair.second_brain_active` for recent facts
4. Check `altair.recheck_registry` for items due
5. Load governing skills: `second-brain`, `initiative-goal-management`, `n8n-workflow-management`

### CLOSE (Mandatory)
1. Write dream to `altair.agent_dreams`
2. Broadcast to `altair.knowledge_bridge` (target='all')
3. ≥1 write-back to `altair.second_brain`
4. Flag items needing Brian's decision

---

## Files Updated This Session

| File | Purpose |
|------|---------|
| `/home/successbrian/.hermes/profiles/altair/SOUL.md` | Agent identity with HWQ/n8n boundary, hardware protocol |
| `/home/successbrian/memory/dual-layer-knowledge-architecture.md` | Master architecture (v2 with boundary) |
| `/home/successbrian/memory/TUI-SESSION-QUICKREF.md` | 30-second startup card |
| `/home/successbrian/memory/hardware-harvesting-protocol.md` | AOOSTAR GEM12 protocol |
| AnythingLLM `sbos-architecture` workspace | v2 document pushed |
| AnythingLLM `hardware-fleet` workspace | Hardware protocol pushed |

---

## Next Session Priorities (from cross-session)

1. **Order Precision 3620 + A2000 12GB** (Brian) — Goal 178
2. **Build 50-image eBay test harness** (Altair) — Task 13112
3. **Benchmark LLaVA-NeXT 7B on A2000** (Altair) — Task 13113
4. **Provision Node Echo Proxmox** (Altair) — Goal 175 Phase 1
5. **DeepSeek top-up** (Brian) — Unblocks enrichment

---

## Anti-Patterns to Avoid (for future sessions)

| ❌ Don't | ✅ Do |
|----------|------|
| Skip CONSULT → ACT → WRITE BACK | Every session must add ≥1 second_brain entry |
| Put simple tasks in n8n | Use HWQ (Init 14) for shell/sql/http/process/monitor |
| Call Node Zero "K11-ALPHA" | Node Zero = srv1485029 (Hostinger VPS) |
| Buy LPDDR5/6400MHz/7500MHz | Soldered memory — cannot harvest |
| Use `planning` status for goals | Use `active` — `planning` violates check constraint |
| Set expires_at > 90 days | Get Brian's approval first |