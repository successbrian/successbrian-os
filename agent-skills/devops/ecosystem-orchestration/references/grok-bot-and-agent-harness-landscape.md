# Grok Bot & Agent-Harness Competitive Landscape (Aug 27, 2026)

Competitive snapshot assembled during the "build Grok Bot's persistent VM into
SBOS" session. Complements `paperclip-patterns.md` / `paperclip-system-research.md`
— those cover Paperclip's mechanics; this covers the **three-way comparison** and
the **build-not-adopt decision**.

## Grok Bot (xAI, beta Aug 11 2026)

xAI's product for creating persistent AI teammates. Do NOT confuse with the Grok
chatbot inside X or the `@bot` announcement account.

- **Architecture:** one managed cloud Linux VM per **user** (not per bot). All of a
  user's Bots share files, browser cookies, signed-in sessions, and CLI creds.
- **Bot =** name + role + memory + skills + routines + approval rules + access to
  plugins/browser/CLI/local computer.
- **Key limitation — no model picker.** xAI manages models with automatic failover.
- **Platforms:** macOS + Windows desktop apps, iPhone iOS 18+. NO Linux client, no
  Android.
- **Pricing:** SuperGrok Heavy $300/mo, Cursor Ultra $200/mo, Cursor Teams $120/seat/mo.
- **Access tiers:** SuperGrok Plus/Heavy, Cursor Pro+/Ultra, Cursor Teams Standard/Premium.
  Plain Cursor Pro is explicitly EXCLUDED.
- **The one thing SBOS lacks:** a managed persistent cloud computer that survives
  sessions without you operating the infra.

## Paperclip (open-source, ~79K stars, TypeScript, MIT)

"If OpenClaw is an employee, Paperclip is the company." Node.js + React UI.

Four pillars: Agentic Task Manager · Org Chart (RBAC, scoped secrets) · Agent
Employee Training (Skill Studio + evals) · Agentic OS (cross-provider runtime,
sandboxing, MCP, cost controls, SSO/GRC).

Its genuinely-better-than-SBOS features are all **governance/control-plane**:
per-agent budgets that STOP the agent when spent, immutable ticket/tool-call audit
trail, org-chart RBAC, and a mobile-ready React dashboard.

## Three-way scoreboard

| Capability | Grok Bot | Paperclip | SBOS |
|---|---|---|---|
| Real revenue-generating work | demo | depends | **ahead** (lead gen, enrichment, flipping, content) |
| Self-hosted / model-agnostic | no (xAI, no picker) | yes | yes |
| Org chart + RBAC | shared trust boundary | **strong** | implicit (A2A roles, worker_type) |
| Per-agent budget enforcement | usage caps | **stops agents** | fragmented |
| Ticket / audit trail | partial | **immutable** | partial (knowledge_bridge) |
| Unified dashboard + mobile | desktop apps | **React UI** | here.now dashboards, no org view |
| Skills / training | skills+routines | Skill Studio | **273 skills** + sbos-skill-registry |
| Persistent cloud computer | **managed VM** | BYO | fleet exists, auto-provision via sbos-vm-orchestrator |
| Shared infra depth (Vault/etcd/mTLS/PgBouncer/Prom) | no | partial | **enterprise-grade** |
| Data scale (real records) | no | no | **205M-row people_unified** |
| Redundant inter-agent comms | partial | partial | **5 layers** (A2A, email, PG bridge, pow-wows, huddles) |

**Bottom line:** SBOS is ahead where it matters (real work, infra depth, data) and
behind where it's visible (governance, budgets, audit, dashboard). Grok Bot is not
in the same league — a polished single-user tool with a managed VM, no org/governance.

## Decision: build, don't adopt

Replacing SBOS with Paperclip would trade a deeper system for a shallower one and
surrender the self-hosted advantage. Build the missing governance features on top
of what SBOS already owns.

The "Agentic OS" half of Paperclip is already being built into SBOS:
- `sbos-vm-orchestrator` = Paperclip's managed compute / Grok Bot's cloud computer
  (self-hosted, model-agnostic, **one VM per bot** — fixes Grok Bot's shared-trust flaw)
- `sbos-skill-registry` = Paperclip's Skill Studio (private, Node Echo)

## Remaining governance gaps (build roadmap)

Three workstreams, all in the same "governance/control-plane" category:

1. **Budget Governor** — per-agent monthly token/cost caps in `public.agent_budgets`,
   enforced by a Lyra/Mavity watch cycle that pauses cron jobs at the limit
   (mirrors Paperclip's "agents stop when spent").
2. **Ticket/Audit Table** — `public.agent_audit` with tool-call tracing
   (agent, action, cost, decision, timestamp) via a thin wrapper — forensic-grade log.
3. **Org Chart + RBAC** — `public.agent_roles` with scoped permissions, surfaced in a
   single plain-HTML here.now dashboard (no PWA, per Brian's spec).

## Source notes

Grok Bot details from flaviocopes.com "A deep dive into Grok Bot" (Aug 22, updated
Aug 26 2026) + x.ai/docs/grok-bot. Paperclip from github.com/paperclipai/paperclip
README (fetched Aug 27 2026). Pricing/access tiers move fast in beta — re-verify
before citing as current.
