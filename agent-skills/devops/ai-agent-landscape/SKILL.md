---
name: ai-agent-landscape
description: "Compare Grok Bot, Paperclip, Hermes, OpenClaw, Claude Code."
version: 1.1.0
author: Altair
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [agent-comparison, grok-bot, paperclip, openclaw, hermes-agent, claude-code, autonomous-agents, sbos-positioning]
    related_skills: [autonomous-ai-agents, hermes-agent, sbos-orchestration]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# AI Agent Landscape — Comparative Reference

This skill captures the competitive landscape of autonomous AI agent platforms as of August 2026. Use it when the user asks "which agent should I use?" or "how does X compare to Y?" or "how good is SBOS vs the field?"

## Quick Comparison Table

| Tool | Best Fit | Persistent Environment | Main Tradeoff |
|------|----------|------------------------|---------------|
| **Grok Bot** (xAI) | Repeated cross-app work by named AI teammates | One shared managed cloud computer per user | Simple & integrated, but beta limits, shared trust boundary, no model picker |
| **Paperclip** (open source) | Orchestrating a *team* of agents as a "company" — org chart, budgets, governance, ticketing | Bring-your-own-agent runtime (OpenClaw, Claude Code, Codex, Cursor, Bash, HTTP) | Strong governance/UI layer, but you supply all the actual doing-agents and infra |
| **Hermes Agent** (Nous) | Self-hosted teams of named Bots with model & infra control | Persistent per-Bot profiles on local, remote, or cloud backends (Daytona, Modal, SSH, Docker) | Full control & model choice, but you operate runtime, credentials, updates, security |
| **OpenClaw** | Customizable personal assistant you operate yourself | Runs on your devices or infrastructure | Maximum flexibility & model choice; ALL setup, security, updates, ops on you |
| **Claude Code** (Anthropic) | Deep software work in a repository & terminal | Local or managed coding environments | Excellent coding focus; not a general cross-app operations desktop by default |
| **ChatGPT Work** (OpenAI) | Local work on your computer or isolated cloud tasks | Local sessions or isolated cloud execution | Broad local/cloud workflow, but cloud browser doesn't reuse local signed-in sessions |
| **Notion Custom Agents** | Background workflows where Notion is the system of record | Persistent agent config, triggers, activity history | Strong inside Notion & connected workspaces; narrower than a whole computer |
| **Zapier / n8n / code** | Stable event-driven automation | Workflow state & logs | Predictable & testable; less able to navigate ambiguous interfaces or make judgment calls |

## Grok Bot — Key Facts (Beta, Aug 2026)

**What it is:** xAI's commercial product for creating persistent AI teammates. Not open source. No "Open Bot" or open-source clone exists.

**Architecture:**
- One managed Linux VM per **USER** (not per Bot) — all your Bots share files, cookies, sessions, credentials
- Bot = name + role + memory + skills + routines + approval rules + plugins/browser/CLI/local-computer access
- No model picker — xAI manages models with automatic failover

**Access Tiers:**
- SuperGrok Heavy ($300/mo), SuperGrok Plus
- Cursor Ultra ($200/mo), Cursor Pro+
- Cursor Teams Standard ($120/seat/mo), Premium
- Plain Cursor Pro = **NO access**
- One-time trial for everyone else (7-day usage credit, non-restorable)

**Platforms:** macOS/Windows desktop apps, iPhone iOS 18+. **No Linux desktop app. No Android.**

**When to choose Grok Bot:** You want xAI to manage the computer and package the whole experience. You accept beta limits, shared trust boundary, and no model control.

## Paperclip — Key Facts (Aug 2026)

**What it is:** Open-source (MIT) Node.js server + React UI that orchestrates a team of AI agents to run a business. ~79k stars, ~14.5k forks, TypeScript. GitHub: `paperclipai/paperclip`.

**Core framing: "If OpenClaw is an employee, Paperclip is the company."**

**The four pillars:**
1. **Agentic Task Manager** — declare intent, agents work, you verify (approvals, review gates, auditable routines)
2. **Org Chart for Agents** — mixed human+agent org chart, roles, permissions, RBAC, scoped secrets, company boundaries
3. **Agent Employee Training** — Skill Studio, shared org-wide skills, evals, performance reviews
4. **Agentic OS** — cross-provider runtime, sandboxing, MCP servers, SSO/GRC/RBAC, cost controls

**Killer features SBOS is missing:**
- **Budget enforcement that STOPS agents** at per-agent monthly limits (no runaway cost)
- **Immutable ticket system** — every conversation traced, every tool call + decision logged
- **One org-chart dashboard** — mobile-ready React UI, hierarchies, reporting lines
- **Multi-organization** — one deployment, many orgs, complete data isolation

**"Bring your own agent"** — anything that can receive a heartbeat is hired (OpenClaw, Claude Code, Codex, Cursor, Bash, HTTP). It's a control plane, not a runtime — you supply the doing-agents.

**When to choose Paperclip:** You want the governance/company layer and already have (or will supply) individual agents. Best when the problem is "I have 20 agent terminals and lose track of what each does."

## Hermes Agent — Key Differentiators

- **Profiles = isolation** — each Bot gets its own config, memory, skills, credentials, chat history
- **Backend flexibility** — local terminal, Docker, SSH, Daytona, Modal cloud backends
- **Model choice** — any provider (OpenRouter, Anthropic, OpenAI, DeepSeek, local, 15+ others)
- **Multi-platform gateway** — Telegram, Discord, Slack, WhatsApp, Signal, Matrix, Email, API Server, Webhooks
- **Self-improving via skills** — persists reusable procedures as skills that load in future sessions
- **You operate it** — runtime, credentials, updates, security, network exposure, incident response

**When to choose Hermes:** You want the named-Bot model with self-hosting, model choice, and control over where work runs.

## OpenClaw — Key Differentiators

- Open-source personal assistant running on your devices
- Isolated browser profile or existing signed-in Chrome session
- You choose models and infrastructure
- You own gateway, updates, credentials, network exposure, permissions, incident response

**When to choose OpenClaw:** You want to tune every part and are comfortable securing it. Maximum flexibility, all ops on you.

## Where SBOS Sits (the honest read - updated Sep 2026)

SBOS = Hermes (control plane) + OpenClaw (personal assistant/browser) + ~17 live A2A agents + enterprise shared infra (Vault, etcd, step-ca mTLS, PgBouncer, Prometheus/Grafana/Loki, Qdrant, AnythingLLM) + 205M-row people_unified + 273 skills + 5 redundant comms layers (A2A, email, PG knowledge_bridge, pow-wows, huddles).

**SBOS is ahead on the bottom half (infra, training, data, real work):**
- Real revenue-generating workloads (lead gen, enrichment, hardware flipping, content)
- Enterprise-grade shared infra depth
- Data scale (205M rows) no other harness touches
- 273 accumulated skills + a private skill registry
- 5 redundant inter-agent comms layers
- **Lead capture infrastructure** for replicated websites (users like Gina's team build/promote their own sites using Brian's training)
- **AI-based nurture system** focus (WhatsApp, email, video with engagement tracking and AI-generated follow-ups)

**SBOS is behind on the top half (governance, budgets, audit, dashboard) — Paperclip's strength:**
1. **Budget enforcement** — nothing throttles a runaway cron loop at a per-agent limit
2. **Immutable audit trail** — knowledge_bridge/agent_dreams capture messages, not every tool call + cost + decision
3. **One org-chart dashboard with RBAC** — roles are convention (Meghan=CEO, Altair=VP Infra), not enforced permissions with scoped secrets

**Updated assessment based on Sep 2026 learnings:**
- SBOS now exceeds Paperclip in **real-world workload execution** (functional lead capture, enrichment pipelines, hardware flipping)
- SBOS lags in **governance instrumentation** (budget caps, immutable tool-call auditing, enforced RBAC)
- The user's focus is on **building systems for users to utilize** (like Gina's team using replicated lead sites) rather than direct lead distribution
- Priority is on **AI-based nurture effectiveness** (WhatsApp opt-in, video engagement tracking, AI-generated emails) over perfect governance

**The fix remains**: build the three missing governance features on top of SBOS rather than adopting Paperclip:

1. **Budget Governor** — per-agent monthly token/cost caps in `public.agent_budgets`, enforced by a watch cycle that pauses cron jobs at the limit
2. **Ticket/Audit Table** — `public.agent_audit` with tool-call tracing (agent, action, cost, decision, timestamp)
3. **Org Chart + RBAC** — `public.agent_roles` with scoped permissions, surfaced in a single here.now dashboard (no PWA, plain HTML)

See `sbos-skill-registry` and `sbos-vm-orchestrator` — these build Paperclip's fourth pillar (Agentic OS) self-hosted: Skill Studio + managed persistent compute per bot.

**Recent SBOS-specific advancements (Sep 2026):**
- Action items 384-387: Token usage tracking, parameter count estimation, hardware requirement calculator, and job accuracy analysis for Penny (7B) and Morpheus (14B) models
- Skin lead capture system with WhatsApp field collection for Hiro.fm audio campaigns
- Continuous task review and automated testing frameworks under development

**Governance failure analysis (this session, Sep 8 2026):**
- Root cause confirmed: planning layer works, execution layer absent
- All 11 agents dead since May 2026 (last_heartbeat = 2026-05-03)
- 113 tasks created in 7 days → 112 pending, 1 in_progress, 0 completed
- 55 active goals, all monthly_actual = 0
- See `references/sbos-governance-failure-analysis.md` for full DB evidence and fix plan

## Background Agents & "Snappy + Autonomous" Landscape (Sep 2026)

Brian's product thesis — snappy chat + heavy autonomous background work + fast return to
the chat flow — is a live, named area: **"background agents" + "agent inbox" + "async
tools."** Canonical references: Anthropic Claude Code "background agents" (native) and
OpenAI "background agents" (DevDay Oct 2025). Closest OSS match to the snappy-chat
requirement: `mikegc-aws/async-agentic-tools` ("model keeps talking while tools run in
the background"); canonical OSS background-agents impl: `ColeMurray/background-agents`
★3.2k; inbox UX: `cloudflare/agentic-inbox` ★7.7k + `langchain-ai/agent-inbox` ★1.1k;
memory/persistence: `letta-ai/letta` (MemGPT).

**Wedge:** all competitors are developer/coding-tool shaped — nobody owns "snappy chat +
background autonomy + fast return" as a productized personal chief-of-staff layer for
non-developers. That is the Senior VP Agent wedge.

Full repo list + stars: `references/background-agents-landscape-sep2026.md` (feeds Goal 1796).

## Decision Heuristic

```
IF user wants managed experience + easy start + cross-app workflows
  → Grok Bot (pay xAI, accept beta constraints)

ELSE IF user wants the governance/company layer (org chart, budgets, tickets)
  AND is willing to supply the doing-agents
  → Paperclip (but it won't do the real work for you — it coordinates)

ELSE IF user wants self-hosted + model choice + multi-Bot teams + gateway platforms
  → Hermes Agent (operate it yourself)

ELSE IF user wants maximum DIY flexibility + local-first + personal assistant
  → OpenClaw (build & secure it yourself)

ELSE IF main job is deep repo coding
  → Claude Code

ELSE IF work lives entirely in Notion
  → Notion Custom Agents

ELSE IF deterministic event-driven automation
  → n8n / Zapier / code

IF user already runs SBOS (Hermes + OpenClaw + A2A + shared infra)
  → do NOT adopt Paperclip; build the 3 missing governance features instead
  → (budget governor + audit table + org-chart RBAC)
```
