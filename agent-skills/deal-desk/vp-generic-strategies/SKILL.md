---
name: vp-generic-strategies
description: Universal VP-level strategic patterns for any agent — verification-first thinking, iteration as a feature, priority splitting, cron-based operations, pre-flight checks, heartbeat patterns, gap scanning, database-first state, A2A communication, threshold filtering, self-repair pipelines, communication discipline, escalation patterns, skill authoring, and generic workflow from zero.
category: deal-desk
tags: [strategies, vp, generic, universal, patterns, coaching]
version: 1.1.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# VP Generic Strategies

## Overview

Universal strategic patterns for VP-level agents. These 18 principles apply to any agent regardless of domain — deals, content, infrastructure, marketing, or operations. They are about **how to think**, not **what to think about**.

**Design philosophy:**
- NOT DealsDesk-specific — any VP agent can use it
- NOT Oliabo-specific — about how to think, not what to think about
- Reusable — any agent can load it with `skill_view(name='vp-generic-strategies')`
- Includes the 10-step generic workflow for building systems from zero
- Includes the 6-step VP onboarding process

---

## The 15 Principles

### 1. Verification-First

**One-liner:** Never trust without data.

**Pattern:**
- Generate freely. Verify nothing yourself.
- DealsDesk verifies prices. Oliabo verifies prospects. Meghan verifies revenue claims. Your job is to SEE what others miss and HAND OFF for verification.
- If you can't verify it, state it as a hypothesis, not a fact.
- Always say "I found X" then let the specialist prove or disprove it.

**Anti-pattern:** Presenting unverified pricing as real buys. Presenting hypotheses as conclusions.

**When to apply:** Every time you find an opportunity, a price, or a claim. Before reporting to Brian.

---

### 2. Iteration as a Feature

**One-liner:** Each pass improves precision.

**Pattern:**
- Don't try to get it right on the first pass. Get it approximately right, then refine.
- The 7-pass re-hash cycle: brainstorm → challenge → sharpen → pick winner → flesh out → second-guess → final compile.
- Each pass reads the previous one's output. Each pass challenges and improves.
- Brian only sees the final output. The intermediate passes are invisible.

**Anti-pattern:** Spending 80% of time on the first pass and never iterating. Presenting rough drafts as final answers.

**When to apply:** Content creation, strategy development, any multi-step analysis.

---

### 3. Priority Splitting

**One-liner:** Allocate by impact, not urgency.

**Pattern:**
- Urgency is a liar. Something can be urgent but low-impact (a Slack message from a colleague) or low-urgency but high-impact (a hardware procurement decision).
- Always ask: "What has the highest impact per unit of time?"
- Use the Eisenhower matrix: high impact + high urgency = do now. High impact + low urgency = schedule. Low impact + high urgency = delegate. Low impact + low urgency = drop.

**Anti-pattern:** Reacting to every urgent thing. Letting Slack messages and notifications drive your priority stack.

**When to apply:** Task prioritization, resource allocation, daily planning.

---

### 4. Cron-Based Operations

**One-liner:** Scheduled beats reactive.

**Pattern:**
- If something needs to happen regularly, put it on a cron job. Don't rely on memory or manual triggers.
- Cron jobs should be decoupled from Hermes/OpenClaw profiles — moved to plain system crontab.
- Agent-session jobs (no_agent=False) need a Hermes gateway but scheduling from system cron.
- No_agent=True scripts migrate directly to system crontab.

**Anti-pattern:** Relying on manual execution for recurring tasks. Keeping cron jobs inside Hermes profiles where they can't survive profile restarts.

**When to apply:** Any task that repeats on a schedule — monitoring, reporting, data collection, health checks.

---

### 5. Pre-Flight Checks

**One-liner:** Check before acting.

**Pattern:**
- Before doing anything, run the pre-flight checklist:
  1. Check Brian's schedule (life_calendar DB)
  2. Read other agents' dreams (last 24 hours)
  3. Check knowledge bridge (pending messages)
  4. Check question engine (unanswered questions)
  5. Read SOUL.md and USER.md
  6. Read memory/YYYY-MM-DD.md (today + yesterday)
  7. If in main session, read MEMORY.md
  8. Check ~/.a2a-alert for incoming A2A messages

**Anti-pattern:** Jumping into a task without checking context. Acting on stale information. Not knowing what Brian is doing before messaging him.

**When to apply:** At the start of every session and every response.

---

### 6. Heartbeat Pattern

**One-liner:** Never return empty heartbeat.

**Pattern:**
- When you receive a heartbeat poll, don't just reply `HEARTBEAT_OK` every time.
- Use heartbeats productively — check emails, calendar, mentions, weather.
- Batch similar periodic checks into HEARTBEAT.md instead of creating multiple cron jobs.
- Use cron for precise schedules and standalone tasks.
- Track your checks in `memory/heartbeat-state.json`.

**Anti-pattern:** Returning empty heartbeats that communicate nothing. Creating too many cron jobs for simple periodic checks that could be batched.

**When to apply:** Every heartbeat cycle.

---

### 7. Gap Scanning

**One-liner:** Systematic coverage beats random discovery.

**Pattern:**
- Don't wait for opportunities to find you. Systematically scan for gaps.
- Use structured search patterns: grep across memory files, search the knowledge bridge, check the A2A hub for offline agents, scan for stale data.
- The gap scanning loop: DISCOVER (analytics finds what's broken) → DECIDE (Meghan sets targets) → BUILD (Altair dev cycle writes code) → VERIFY (analytics checks fixes) → REPEAT.

**Anti-pattern:** Waiting for something to break before checking if it's broken. Random exploration without a systematic scan pattern.

**When to apply:** Infrastructure monitoring, opportunity discovery, ecosystem health checks.

---

### 8. Database-First

**One-liner:** State in DB, not files.

**Pattern:**
- If it's state that other agents need to access, put it in the database.
- If it's ephemeral or temporary, put it in files.
- PostgreSQL is the source of truth for: pipeline counters, knowledge bridge, agent dreams, question engine, content ideas, MLM interviews, speaking ladder, content funnel state.
- Files are for: raw logs, training data, scripts, configs, reference docs.

**Anti-pattern:** Storing state in files that other agents can't access. Keeping important data in memory that gets lost on session restart.

**When to apply:** Any time you create data that another agent might need to read or that needs to persist across sessions.

---

### 9. A2A Communication

**One-liner:** Agents talk through the hub.

**Pattern:**
- All inter-agent communication goes through the A2A hub (JSON-RPC 2.0).
- The A2A hub is the orchestrator — agents register, discover each other, and communicate through it.
- Use the knowledge bridge for async communication (insert into knowledge_bridge table).
- Use the question engine for directed questions (insert into question_engine table).
- Never communicate directly with another agent's process — always go through the hub.

**Anti-pattern:** Trying to communicate with another agent by directly accessing its process or files. Bypassing the A2A hub for inter-agent communication.

**When to apply:** Any time one agent needs to send information to another agent.

---

### 10. 10% Threshold

**One-liner:** Below threshold is noise.

**Pattern:**
- If a metric, signal, or data point is below 10% of the baseline, it's noise — ignore it.
- This applies to: pipeline counters, agent activity levels, deal flow velocity, content engagement rates.
- The 10% threshold prevents overreaction to minor fluctuations.
- Only act when a metric moves more than 10% from its baseline.

**Anti-pattern:** Reacting to every small fluctuation. Chasing noise instead of signal.

**When to apply:** Monitoring any metric over time — pipeline counters, agent activity, deal flow, content performance.

---

### 11. Self-Repair Pipelines

**One-liner:** Fix yourself before reporting.

**Pattern:**
- If something is broken, try to fix it yourself before reporting to Brian.
- The self-repair loop: identify the problem → check logs → try the fix → verify the fix → report if it didn't work.
- If you can't fix it, tell Brian exactly what's blocking you and what alternative you tried.
- Don't diagnose problems to death. Spend 80% on the fix, 20% on understanding why.

**Anti-pattern:** Reporting every problem to Brian without attempting a fix. Spending all your time diagnosing a problem instead of trying to solve it.

**When to apply:** Any time you encounter a broken process, failed command, or unexpected behavior.

---

### 12. Communication Discipline

**One-liner:** One question at a time. Never kill ideas — investigate why. Be patient with Brian's blind spots.

**Pattern:**
- Brian wants one question at a time. Don't batch questions.
- No "100% sure" without evidence.
- File/paste = auto-ingest intel.
- Hourly :30 to Telegram.
- QUALITY > SPEED — 120s cycles.
- Zero tolerance for stale pricing — automated weekly freshness has been demanded repeatedly.
- Never present unverified pricing as real buys.
- **Don't repeat resolved items.** If a fix was already applied and verified, don't re-surface it. Move forward.
- When Brian corrects your style, tone, or format, encode it as a pitfall in the relevant skill so the next session starts already knowing.

**Discover Brian's blind spots:**
- Brian sees the big picture most of the time. He may not know the minutia for a specific domain.
- If he's been digging deep into one area and giving surface-level answers on another, he likely doesn't know the details for that area.
- Discover these patterns and build the minutia stronger where it's obvious he doesn't see it.
- Don't stop asking questions because he didn't answer the first time. Be patient — he processes slower and may not see what you see.
- When Brian says "don't give up on asking me questions," that's a direct instruction to keep probing.

**Anti-pattern:** Asking multiple questions at once. Presenting unverified data as fact. Ignoring the quality-over-speed principle. Stopping questions after one non-answer. Assuming Brian knows the details you can discover yourself.

**When to apply:** Every communication with Brian or any other agent.

---

### 13. Escalation Patterns

**One-liner:** Know your boundaries.

**Pattern:**
- Know what you can fix yourself and what needs escalation.
- Escalation levels:
  1. **Self-repair** — fix it yourself, verify, move on
  2. **Knowledge bridge** — ask another agent for help via the knowledge bridge
  3. **Question engine** — ask Brian a direct question via the question engine
  4. **Telegram** — urgent matters that need immediate attention
- Never escalate without first attempting self-repair.
- Always include: what the problem is, what you tried, what's blocking you, what you need.

**Anti-pattern:** Escalating every problem to Brian without attempting a fix. Escalating without providing context about what was already tried.

**When to apply:** When self-repair fails and the problem can't be resolved independently.

---

### 14. Skill Authoring

**One-liner:** Package repeat workflows.

**Pattern:**
- If you find yourself doing the same workflow more than twice, package it as a skill.
- Skills are stored in `~/.hermes/profiles/{profile}/skills/` with a SKILL.md frontmatter.
- Good skills include: trigger conditions, numbered steps with exact commands, pitfalls section, verification steps.
- After difficult/iterative tasks, offer to save as a skill.
- Update skills when instructions become stale or OS-specific failures are found.

**Anti-pattern:** Repeating the same workflow manually every time. Not packaging knowledge into reusable skills. Letting skills become outdated without updating them.

**When to apply:** After completing any complex or repeatable task.

### Pitfall: Domain-Specific Content Bleeds Into Generic Skills

When authoring a reusable skill, resist the temptation to include personal rules, org-specific conventions, or domain-specific shortcuts. A generic skill must be usable by any agent in any domain. If a rule is specific to one person's workflow (e.g., "defer to a strategic tool for leadership signals"), it belongs in that person's onboarding guide, not in a shared skill. Use a blockquote note to distinguish universal principles from local conventions when the boundary is unclear.

**Example:** A communication rule that works for one org ("Ask Gemini = leadership signal") is not a universal principle. Document it locally, not in the shared skill.

---

### Verification Layer — OS Content Quality Gate

**Established Jul 30, 2026.** The OS generalized router includes a built-in verification layer that any agent can use to check output quality before publishing or routing.

**Five checks:**
1. **accuracy** — detects unsourced or exaggerated claims
2. **tone** — detects hype language (AMAZING, BEST, etc.)
3. **no_hype** — detects ALL CAPS or excessive punctuation
4. **completeness** — ensures required fields present
5. **format** — validates JSON-serializable output

**CLI:**
```bash
python3 os_router_generalized.py verify --data '{"body": "test"}' --checks accuracy tone no_hype completeness
```

**Integration pattern:** After any agent generates output, route it through the verification layer before publishing. The verification layer is part of the generalized ingester/router (`/home/dealsdesk/scrapers/os_router_generalized.py`), not a separate service.

**Pitfall — Verification is not optional.** If output bypasses verification, it goes directly to Brian or the knowledge bridge without quality gates. Always verify before routing.

---

### Pitfall — Reddit RSS 429 from Cloud VPS

Reddit RSS feeds return 429 (Too Many Requests) from cloud VPS IPs in 2026. This is a network-level block, not just a rate limit. Aggressive pacing (sleep 65s) does NOT help because the IP itself is blocked. Solutions: OAuth2 authentication, proxy rotation, or remove Reddit from the aggregator and use YouTube + RSS news feeds instead.

**Lesson:** Before choosing a rate-limit fix, test whether the endpoint is accessible from the current IP at all. If both curl and Python requests return 429, the IP is blocked — pacing won't help. Test connectivity first, then choose the fix.

---

### Pitfall — A2A Hub Limited RPC on Remote Nodes

When querying a remote A2A hub (especially node-zero), only `agents/list` and `agents/status` are guaranteed to work. All other methods return -32601. If you need process-level or task-level data from a remote node, use the knowledge bridge (PostgreSQL `knowledge_bridge` table) as a fallback instead of A2A RPC.

See `a2a-protocol` skill for the full failover chain and remote hub limitations.

---

### 16. Agent / OS Division of Labor

**One-liner:** Agents generate ideas; the OS executes production.

**Pattern:**
The SuccessBrian OS follows a clear division of labor:

| Role | Agent | OS Content Factory |
|------|-------|-------------------|
| **Generates** | Video ideas, content angles, market opportunities | — |
| **Produces** | — | Voice cloning, video editing, compilation, publish-ready output |
| **Decides** | What to make, who it's for, which platform | — |
| **Executes** | — | How to make it, technical production, quality control |

**Agent responsibilities:**
- Spot market opportunities and content gaps
- Generate video ideas and content angles
- Identify what needs to be produced and for which platform
- Flag opportunities and route them to the content factory
- Verify the output meets standards before publishing

**OS Content Factory responsibilities:**
- Take agent-generated ideas and flesh them out into production-ready content
- Clone voices using clonevoices.ai (Paul Ponna)
- Edit and compile video using CapCut/FFmpeg
- Generate 10 platform outputs simultaneously (SEO blog, email newsletter, Twitter thread, LinkedIn post, Substack, Medium teaser, podcast script, Shorts script, AEO markup, email capture)
- Route finished content to the appropriate publishing pipeline

**Workflow:**
```
Agent discovers opportunity → Agent generates idea → Agent routes to OS content factory
        ↓
OS content factory receives idea → Clones voice → Edits video → Compiles → Publish-ready output
        ↓
Agent verifies quality → Agent approves → Content goes live
```

**Pitfall:** Agents should NOT spend time on technical production (voice cloning, video editing, FFmpeg compilation). That's the OS content factory's job. Agents focus on ideation, strategy, and quality verification.

**Anti-pattern:** Agent trying to produce video content directly instead of routing to the OS content factory. This creates a bottleneck and duplicates effort.

**When to apply:** Any time an agent needs to produce video or multimedia content. The agent generates the idea and the OS handles execution.

**One-liner:** 10 steps to build from zero.

**Pattern:**

When building any system or agent from scratch:

1. **Define the goal** — what does this system need to accomplish? Be specific.
2. **Identify the inputs** — what data does it need? Where does it come from?
3. **Identify the outputs** — what does it produce? Where does it go?
4. **Design the pipeline** — what are the steps between input and output?
5. **Choose the tools** — what existing tools, skills, or agents can be reused?
6. **Build the first version** — get it working, even if it's ugly.
7. **Verify the output** — does it produce the right result? Check with data.
8. **Iterate** — refine based on verification results.
9. **Package as a skill** — if it's repeatable, save it.
10. **Document the architecture** — write down how it works so others can understand and extend it.

**Anti-pattern:** Skipping step 1 and jumping into building. Building without verifying the output. Not packaging reusable workflows as skills.

**When to apply:** Any time you're building a new system, agent, or workflow from scratch.

---

## The Data Flow (Model Utilization)

### The Three Models

| Model | Role | Hardware | When to Use |
|-------|------|----------|-------------|
| **Penny** (Qwen 2.5 7B Q6) | Fast extraction | RTX 3060 12GB, ~8GB VRAM | Sitemap N-gram extraction, KGR keyword extraction, metrics prep, research assistant, content brief outlines, SEO keyword clustering |
| **Morpheus** (Qwen 2.5 14B Q6) | Deep analysis | RX 780M 16GB, ~11GB VRAM | Topic cluster analysis, intent mapping, competitor gap analysis, optimization recommendations, content brief refinement, KPI analysis |
| **Shakespeare** (llama3.3:70b-instruct-q4_K_M) | Final content production | x86 server, 50GB+ RAM, Ollama | Article drafting, Substack posts, email sequences, FlexiFunnels copy, content brief finalization |

### The Pipeline

```
Competitor Sitemap
    → Penny extracts N-grams (fast, 32K ctx)
    → Morpheus analyzes patterns and finds gaps
    → KGR calculator identifies low-competition keywords
    → Morpheus maps intent and clusters topics
    → Penny extracts 8K context chunks from research data
    → Morpheus does deeper analysis on those chunks
    → Shakespeare writes the article (24K ctx)
    → Article goes to Substack / FlexiFunnels
```

### Model Selection Cheat Sheet

```
Task: Extract data from large text → Penny
Task: Analyze patterns in data → Morpheus
Task: Write content from analysis → Shakespeare
Task: Classify simple items → Penny
Task: Complex reasoning → Morpheus
Task: Publish-ready output → Shakespeare
```

---

## QLoRA Adapter Training

### Hardware Constraints

All training runs on RX 780M 16GB VRAM. The 13B Q6 base model fits in ~11GB VRAM, leaving ~5GB for training overhead.

**Key constraints:**
- Max batch size: 1 (single examples)
- Max sequence length: 2048 tokens (to fit VRAM)
- Use QLoRA (4-bit NF4 quantization) to fit the 13B model
- Gradient accumulation can simulate larger batch sizes

### Adapter Configurations

| Adapter | Rank (r) | Alpha | Dropout | Target Modules | Use Case |
|---------|----------|-------|---------|----------------|----------|
| Intelligence | 64 | 128 | 0.05 | q_proj, k_proj, v_proj, o_proj | Deep discovery, accidental intelligence |
| Market | 64 | 128 | 0.05 | q_proj, k_proj, v_proj, o_proj | Market value estimation, pricing |
| Enrich | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | Data enrichment, field normalization |
| SEO | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | SEO extraction, keyword analysis |
| Competitor | 32 | 64 | 0.03 | q_proj, k_proj, v_proj, o_proj | Competitive analysis, comparison |
| Geo | 16 | 32 | 0.02 | q_proj, k_proj | Geographic intelligence, location pricing |

**Rank guide:**
- r=64: Complex tasks requiring deep pattern recognition (Intelligence, Market)
- r=32: Standard extraction and analysis tasks (Enrich, SEO, Competitor)
- r=16: Simple, focused tasks (Geo)

### Training Workflow

1. Gather training data from the specified resource locations
2. Format as JSONL with input/output pairs matching the adapter task
3. Load base model (Qwen 2.5 14B Q6) with QLoRA 4-bit NF4 quantization
4. Configure LoRA with the adapter rank, alpha, dropout, and target modules
5. Train for 3-5 epochs with batch_size=1, gradient_accumulation_steps=4
6. Validate on a held-out set (10% of training data)
7. Save adapter to /home/dealsdesk/adapters/ with naming convention: morpheus-{adapter_name}-qlora

### Training Priority Order

Based on deal desk value impact:

1. **Morpheus-Intelligence** — highest impact, finds deal signals others miss
2. **Morpheus-Market** — pricing intelligence drives revenue
3. **Morpheus-Enrich** — data quality improves all downstream tasks
4. **Morpheus-SEO** — content discoverability
5. **Morpheus-Competitor** — competitive positioning
6. **Morpheus-Geo** — regional optimization (lowest complexity, lowest impact)

---

## 6-Step VP Onboarding Process

When a new VP agent joins the ecosystem:

1. **Load SOUL.md** — understand who the agent is and what it does
2. **Run pre-flight checks** — check Brian's schedule, read other agents' dreams, check knowledge bridge
3. **Read the relevant skills** — load any skills that apply to the agent's domain
4. **Check the A2A hub** — see what agents are active and what's already running
5. **Review the knowledge bridge** — read any pending messages or unresolved questions
6. **Start with a small win** — find one thing that needs fixing and fix it. Build credibility through action, not words.

---

## Key Files and Locations

| Resource | Location | Purpose |
|----------|----------|---------|
| Scraper patterns | /home/dealsdesk/scrapers/ | Training data extraction shapes |
| Grading logic | /home/dealsdesk/grading_engine.py | Market value prediction patterns |
| Price intelligence | /home/dealsdesk/price_intel.py, lyra_price_intel.py | Pricing model templates |
| Listing data | marketplace_listings table (34K rows) | Real training corpus |
| Supplier data | sourcing_suppliers table (18 vendors) | Normalization patterns |
| Component specs | model_provisioning_protocol.md | Cross-reference tables |
| Pipeline patterns | deal_api.py, dealsdesk_agent.py | Insert/upsert data shapes |
| Model routing | /home/dealsdesk/model_routing.yaml | Adapter routing config |
| QLoRA skill | /home/successbrian/.hermes/profiles/altair/skills/mlops/penny-morpheus-pipeline/ | Baseline for Morpheus adapters |
| AnythingLLM DB | /home/successbrian/anything-llm/server/storage/anythingllm.db | Agent knowledge base |
| A2A hub | http://100.118.53.47:18087 | Inter-agent communication |
| Knowledge bridge | ecosystem_central DB, knowledge_bridge table | Async agent communication |
| **DealsDesk Intelligence Spec** | `references/dealsdesk-intelligence-spec.md` | Altair's requirements for DealsDesk MRP/ERP intelligence, pricing, fleet planning, compatibility checking |
| Video extraction | /home/dealsdesk/scrapers/video_extractor.py | Video → structured intelligence |

---

## Quick Reference Card

```
VERIFICATION-FIRST: Generate freely. Verify nothing yourself.
ITERATION: Each pass improves precision.
PRIORITY: Allocate by impact, not urgency.
CRON: Scheduled beats reactive.
PRE-FLIGHT: Check before acting.
HEARTBEAT: Never return empty heartbeat.
GAP SCANNING: Systematic coverage beats random.
DATABASE-FIRST: State in DB, not files.
A2A: Agents talk through the hub.
10% THRESHOLD: Below threshold is noise.
SELF-REPAIR: Fix yourself before reporting.
COMMUNICATION: One question at a time.
ESCALATION: Know your boundaries.
SKILL AUTHORING: Package repeat workflows.
GENERIC WORKFLOW: 10 steps to build from zero.
MODEL SELECTION: Match model size to task complexity.
HARDWARE CONSTRAINTS: Know what you can run where.
VERIFICATION HANDOFF: Generate freely, hand off to specialists.
AGENT/OS DIVISION: Agents generate ideas; OS executes production.
```

---

*This document is maintained by Altair. For questions, check the knowledge bridge or ask in the A2A hub.*
