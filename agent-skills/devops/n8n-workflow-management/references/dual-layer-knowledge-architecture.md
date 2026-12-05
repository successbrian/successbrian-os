# Dual-Layer Knowledge Architecture (Governed)

## Layer 1: PostgreSQL — Source of Truth (Structured)
| Table | Purpose |
|-------|---------|
| `altair.second_brain` | Verified facts, lessons, learnings — tags, expiry, confidence, verification |
| `altair.brian_decisions` | Brian-locked non-negotiable rules — immutable once answered |
| `public.initiatives` / `public.goals` | SBOS hierarchy — graph structure itself |
| `public.graph_nodes` / `public.graph_edges` | Visual graph — feeds/monetizes/depends_on/blocked_by/runs_through |
| `public.delegation_worker_types` | Specialized AI worker definitions |
| `successbrian_os.high_volume_work_queue` | Centralized task queue — shell/sql/http/process/monitor tasks |
| `public.money_flow` / `stream_budgets` / `money_flow_gates` | Financial checkbooks with enforcement |
| `search_engine_health` / `search_execution_log` | SearXNG cluster health and search logs |
| `research_sessions` / `deep_research_ideas` | Deep research tracking |
| `gemini_manual_queue` / `gemini_scrutiny_rules` / `gemini_scrutiny_log` | Gemini manual loop with scrutiny |

## Layer 2: AnythingLLM — Semantic Layer (RAG)
| Workspace | Slug | Purpose |
|-----------|------|---------|
| SBOS Architecture | `sbos-architecture` | Restructuring rationale, graph design, worker specs |
| Agent Ecosystem | `agent-ecosystem` | Worker capabilities, prompt templates, escalation rules |
| Hardware Fleet | `hardware-fleet` | Node specs, workload assignments, migration plans |
| DealsDesk | `dealsdesk` | Grading engine, hardware pricing, deal hunting |
| Oliabo | `oliabo-campaign` | Lead campaigns, geographic targeting, enrollment |
| Rural | `rural` | Mountain West plumber dispatch marketplace |
| Content SEO | `content-seo` | Blog network, keyword research, SEO pipeline |
| Affiliate | `affiliate-promotion` | Launch intelligence, JV pages, affiliate tracking |
| Infrastructure | `infrastructure-nodes` | Node inventory, deployment patterns |
| Personal | `personal-finance` | Budget tracking, net worth, tax optimization |

## Write Path
Direct SQLite + file copy (bypasses offline document processor)
- DB: `/home/successbrian/anything-llm/storage/anythingllm.db`
- Storage: `/home/successbrian/anything-llm/storage/documents/custom-documents/`

## Anti-Patterns (Enforced)
| ❌ Don't | ✅ Do |
|----------|------|
| Put narrative docs in PostgreSQL | Use AnythingLLM for readable context |
| Put structured facts in AnythingLLM | Use `second_brain` with tags/expiry/confidence |
| Skip `brian_decisions` for rules | All non-negotiables go there with trigger harvesting |
| Use `planning` status for goals | Use `active` — `planning` violates check constraint |
| Set expires_at > 90 days | Get Brian's approval first |
| Trust agent dreams without verification | Consult `second_brain` for verified version |
| Delete stale entries | Mark expired (expires_at = now()) |
| Put simple shell/sql/http tasks in n8n | They belong in `high_volume_work_queue` (Init 14) |
| Create duplicate n8n instances | ONE n8n on Node Zero — bare-metal, NOT Docker |
| Call Node Zero "K11-ALPHA" | Node Zero = srv1485029 (Hostinger VPS), Alpha SBOS = 100.118.53.47 |