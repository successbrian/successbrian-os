---
name: saturday-deliberation
version: 3.0.0
description: Week-long distributed coordination system — replaces the Saturday Pow Wow. Agents write to a shared weekly_coordination table throughout the week at various times. The same goals are accomplished as if all agents were in a conference room for a few hours, but stretched across the full week. v3 adds PostgreSQL-first week-long coordination, distributed task writing, and continuous agent check-ins.
author: Altair
tags:
  - deliberation
  - multi-agent
  - saturday
  - cron
  - infrastructure
requires:
  - python3
  - hermes (for provider fallback via CLI)
  - sensors (lm-sensors)
  - rocm-smi (optional, for AMD GPU)
provides:
  - saturday_gate.py (cron gate wrapper)
  - saturday_deliberation.py (main runner)
  - agent_personas.py (agent perspectives)
  - provider_fallback.py (provider chain)
  - hardware_state.py (hardware telemetry)
  - verification_loop.py (Did-It-Work tracking)
  - token_accounting.py (cloud vs ecosystem token tracking)
  - procurement_planning.py (device procurement, model selection, training queue)
  - deep_research_cycle.py (weekly deep research)
  - output_delivery.py (Telegram & AnythingLLM delivery)
  - saturday-deliberation skill entry point
  - references/dealsdesk-integration.md (DealsDesk persona addition + dry-run results)
  - references/real-deliberation-jul19-2026.md (First parallel deliberation with live agent knowledge)
  - references/provider-empty-output-issue.md (Nemotron via Kilo empty output diagnosis)
  - references/model-fleet-retirement-deliberation.md (Archive vs serve decision framework)
  - references/deliberation-output-format.md (Single-agent JSON output template)
  - references/task-006-model-fleet-archive-deliberation-jul18.md (Task 6: 30-model archive/serve/revenue attribution)
  - references/alternate-execution-jul25-2026.md (Alternate execution path when summit missed — delegate_task fallback)
  - references/weekly-coordination.md (Week-long distributed coordination replacement for Saturday Pow Wow)
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Saturday Deliberation Skill

## Changelog

### v2.0.0 (2026-07-18)
- **Parallel agent execution**: Added `delegate_task` integration for running multiple agent perspectives concurrently per task, with fallback to sequential when unavailable
- **Token accounting module** (`token_accounting.py`): Daily/weekly/monthly tracking of cloud API tokens vs ecosystem-provided tokens, with self-sufficiency targets (90% weekly)
- **Procurement planning module** (`procurement_planning.py`): Device procurement (GPUs, CPUs, RAM, storage), model selection (base model, params, quantization, VRAM/RAM requirements), and training queue management with priority scheduling
- **Deep research cycle** (`deep_research_cycle.py`): Weekly research topic proposal, selection, and review with "gold" discovery evaluation
- **Output delivery module** (`output_delivery.py`): Telegram and AnythingLLM delivery for disagreements, Gamma bridge, token reports, and procurement plans
- **Provider fallback improvements**: Added `get_next_available_provider()` for intelligent provider rotation
- **Hardware state injection**: Existing `hardware_state.py` now used in agent prompts for infrastructure-aware reasoning
- **Did-It-Work verification loop**: Enhanced `verification_loop.py` with task resolution tracking, stagnation detection, and Gamma bridge for Meghan-Gamma planning

### v2.1.0 (2026-07-18)
- **Task 21 procurement deliberation**: First multi-agent deliberation on hardware procurement timeline with live hardware state injection. Key pattern: GPU node approved immediately (blocks training revenue), DDR5 server deferred (90-day lead = capital trap), R740xd DDR4 approved as immediate bridge ($899, 24hr). Reference: `references/task-021-procurement-timeline-deliberation-jul18.md`

### v2.2.0 (2026-07-18 — Session 8 Full 26-Task Run)
- **Full 26-task deliberation completed** with live agent knowledge via `delegate_task` (not CLI subprocess). ~800K tokens processed, 48 agent invocations.
- **PostgreSQL schema corrections**: `deliberation_tasks` table uses `agents_consulted` (not `agents`), `tags` and `agents_consulted` are `text[]` arrays (PostgreSQL array literal `{a,b,c}` format), `opinions` is JSONB. Boolean values must be JSON `true`/`false` (not Python `True`/`False`).
- **Non-English response handling**: Lyra returned Korean text on Task 22 (training queue). Fix: add explicit `RESPOND IN ENGLISH ONLY` constraint to all agent prompts.
- **Three unresolved disagreements** requiring Brian decision:
  1. Task 2: DDR5 R7625 now (Altair/Gamma) vs DEFER + R740xd DDR4 now (Lyra)
  2. Task 7: HOLD/DEFER model switch (Lyra/Gamma) vs Qwen 3 14B / Gemma 5 12B r=32 when GPU arrives
  3. Task 21: Same as Task 2 (procurement timeline)
- **Critical findings requiring immediate action**:
  - DeepSeek API 402 Insufficient Balance (since Jul 14) → SEO + Blog Specialist crons DEAD
  - AnythingLLM: 94.7% orphan rate (3,428 unlinked files), 5/12 workspaces 13+ mo stale, dual-DB confusion, broken HTTP auth
  - Velocity instrumentation = #1 blocker for all 5 revenue streams (zero deal flow measurement)
  - Agent health monitoring: 60% complete (8/9 agents lack systemd services, no heartbeat alerts, no stalled detection)
- **Consensus items ready to execute** (23 tasks): Keep RTX 3060s, DDR5 via EVO-X2/M6 Ultra, fleet health monitoring, Kilo tiered routing, Hotline Redis architecture, AnythingLLM audit cron, weekly review module, effectiveness metrics fix, action item tracking, velocity instrumentation, revenue ops architecture, scout re-architecture, Blog Specialist deployment, affiliate intelligence, lead-to-close automation, training retirement validation, archive 30 LoRAs, freeze training queue, defer model switch, procurement R740xd DDR4 bridge.

### v2.3.0 (2026-07-25 — Alternate Execution Path)
- **Saturday summit missed** (Jul 25, 5:53 PM). Automated runner (`saturday_deliberation.py`) produced complete provider chain failure — all 26 agents returned "ERROR: No output from provider" in subprocess context.
- **Working alternate**: `delegate_task` parallel execution in main session successfully deliberated all 3 unresolved tasks (Tasks 2, 7, 21). Tasks 2 and 7 produced positions (R740XD $899 now; DEFER EVO-X2, buy GPU node). Task 21 was persisted (KILL Hostinger KVM-4 VPS).
- **Key pitfall**: `saturday_gate.py` silently exits with code 0 outside the Saturday 8am-12pm CT window. Missed summits cannot use the gate as an alternate.
- **Key pitfall**: Sequential fallback in subprocess context produces complete failure (all agents error), not just "no knowledge access." The entire provider chain is broken in subprocess context.
- **Key pitfall**: Subagent delegates may report positions without persisting to `tasks.json` — always verify write operations and explicitly instruct subagents to write results.

### v1.0.0 (2026-07-12)
- Initial release: Multi-agent deliberation with 4 personas (Altair, Meghan-Gamma, Lyra, Oliabo)
- Provider fallback chain (Kilo → OpenRouter → LM Studio)
- Cron gate wrapper for 8am-12pm CT Saturday execution
- Task resolution tracking with verification loop

Replaces the fragile CLI subprocess-based `run_all.py` with an in-process deliberation engine that:
1. **Runs only Saturdays 8am-12pm CT** via `saturday_gate.py` cron wrapper
2. **Simulates all agent perspectives in-process** (no subprocess CLI calls that fail)
3. **Provider chain** — Sonic only (DeepSeek cloud removed 2026-12-05; no fallback chain)
4. **Injects live hardware state** into GPU/training/infra tasks
5. **Tracks resolution status** of disagreements week-over-week
6. **Outputs to existing files** (`disagreements.md`, `for_gamma.json`, updated `tasks.json`) for backward compatibility

## Usage

### As a Cron Job (via saturday_gate.py)
```bash
# Cron: every 2h
python3 /home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/saturday_gate.py
```

### As a Skill (direct invocation)
```bash
hermes --profile altair --skill saturday-deliberation -- run
hermes --profile altair --skill saturday-deliberation -- run --dry-run
hermes --profile altair --skill saturday-deliberation -- verify
hermes --profile altair --skill saturday-deliberation -- retire-stale-crons
```

### Manual Run (anytime)
```bash
python3 /home/successbrian/.hermes/profiles/altair/skills/saturday-deliberation/saturday_deliberation.py
```

## Architecture — Week-Long Distributed Coordination (v3.0.0)

The Saturday Pow Wow is replaced with a week-long distributed coordination system. Instead of a synchronous 4-hour Saturday meeting, agents write to a shared `weekly_coordination` table throughout the week at various times. The same goals are accomplished as if all agents were in a conference room for a few hours, but stretched across the full week.

### How It Works

```
Monday    — Week starts. Altair writes weekly goals to weekly_coordination table.
Tuesday   — Agents write progress, blockers, and updates throughout the day.
Wednesday — Mid-week check-in. Agents update status, flag blockers.
Thursday  — Active work. Agents write completed tasks and new findings.
Friday    — Week-end review. Agents write final status, verification notes.
Saturday  — No meeting. Altair reviews the week's coordination table and produces summary.
Sunday    — Rest. No coordination activity.
```

### The weekly_coordination Table

```sql
CREATE TABLE public.weekly_coordination (
    id SERIAL PRIMARY KEY,
    week_start DATE NOT NULL,
    week_end DATE NOT NULL,
    agent_name VARCHAR(100) NOT NULL,
    task_id VARCHAR(100) NOT NULL,
    task_title VARCHAR(255) NOT NULL,
    task_description TEXT,
    category VARCHAR(100),
    priority VARCHAR(20) DEFAULT 'medium',
    status VARCHAR(20) DEFAULT 'pending',
    status_history JSONB DEFAULT '[]',
    assignee VARCHAR(100),
    deadline TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    verification_notes TEXT,
    dependencies TEXT[],
    blockers TEXT[],
    notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(week_start, agent_name, task_id)
);
```

### Views

- `v_current_week_tasks` — Active tasks for the current week
- `v_weekly_summary` — Summary of tasks by agent and status

### Agent Workflow (Throughout the Week)

1. **Write** — Each agent writes to `weekly_coordination` when they have updates
2. **Read** — Agents read the table to see what others are working on
3. **Update** — Agents update status as tasks progress
4. **Verify** — Agents add verification notes when tasks are completed
5. **Review** — Altair reviews the table at week-end and produces summary

### Key Differences from Saturday Pow Wow

| Saturday Pow Wow | Week-Long Coordination |
|------------------|------------------------|
| Synchronous 4-hour meeting | Distributed writes throughout the week |
| Single Saturday block | Continuous coordination Monday-Friday |
| All agents present at once | Agents work at their own pace |
| Immediate consensus | Async consensus via table |
| Gate-gated (8am-12pm CT) | Always accessible |
| Missed summit = lost work | No missed summit — always available |

## Agent Personas (In-Process Simulation)

Each agent has a system prompt defining their domain expertise and perspective. The runner constructs prompts with:
- Task context (id, topic, description, priority)
- Hardware state (injected for relevant tasks)
- Previous opinions (if any)
- Output format: Position / Evidence / Confidence

**Current agents (9):**
- `altair` — VP Infrastructure / Chief Opportunity Scout
- `lyra` — Fixer / Auto-Healing Specialist
- `oliabo-lead` — Lead Gen Strategy / SEO / Cross-City Coordination
- `real-estate-lead` — Real Estate Pipeline / Tax Liens / Mobile Homes / Cash Buyers
- `dealsdesk` — Marketplace Arbitrage / Grading Engine / Cash Buyer Pipeline (PRICE VERIFICATION LAYER)
- `meghan-gamma` — CEO / Gamma Node Orchestrator
- `meghan-pilot` — CEO Backup / KiloCode Free Models
- `meghan-assist-1` — CEO Support / Content / Funnel Ops
- `meghan-assist-2` — CEO Support / Analytics / Tracking

## Provider Fallback Chain

1. Sonic (qwen-a3b, local) - primary
2. `poolside/laguna-m.1:free` (KiloCode) - first fallback
3. `nvidia/nemotron-3-ultra-550b-a55b:free` (Kilo) - second fallback
4. `google/gemini-2.5-flash` (OpenRouter) - third fallback

Checks `hermes auth list --profile altair` for `exhausted` status before each call.

## Hardware State Injection

Queries live system state for hardware-relevant tasks:
- `sensors` (CPU temps, fan speeds)
- `rocm-smi` (AMD GPU: VRAM, temp, utilization)
- `nvidia-smi` (NVIDIA GPU if present)
- `free -m` (RAM)
- `lscpu` (CPU topology)

Injected into prompt context for tasks tagged: `gpu`, `training`, `infrastructure`, `hardware`, `thermal`.

## Did-It-Work Verification Loop

Adds fields to each task in `tasks.json`:
- `resolution_status`: `pending` | `resolved` | `stagnant` | `superseded`
- `resolved_at`: ISO timestamp
- `resolution_notes`: what was decided/done
- `verification_notes`: evidence it worked

On each Saturday run:
1. Load previous `disagreements.md`
2. Check tasks with `resolution_status != resolved`
3. Flag `stagnant` if > 2 weeks unresolved
4. Include in new deliberation context
5. Update `disagreements.md` with resolution tracking section

## Backward Compatibility

- Reads/writes existing `/home/successbrian/deliberations/tasks.json`
- Writes `disagreements.md` in same format (appends verification section)
- Writes `for_gamma.json` in same format
- No schema migration needed — new fields are optional

## Cron Management — Week-Long Coordination (v3.0.0)

The Saturday Pow Wow cron is replaced with distributed coordination throughout the week.

### Week-Long Coordination Cron (Replaces Saturday Pow Wow)

| Day | Time | Action |
|-----|------|--------|
| Monday | 9am | Altair writes weekly goals to `weekly_coordination` table |
| Tuesday | All day | Agents write progress, blockers, updates |
| Wednesday | 9am | Mid-week check-in — agents update status |
| Thursday | All day | Active work — agents write completed tasks |
| Friday | 5pm | Week-end review — agents write final status |
| Saturday | 10am | Altair reviews week's coordination table, produces summary |
| Sunday | — | Rest, no coordination |

### Agent Check-In Pattern

Each agent writes to `weekly_coordination` when they have updates. No specific time required — agents work at their own pace throughout the week.

### Skill Commands

```bash
# View current week's tasks
hermes --profile altair -- skill saturday-deliberation -- view-week

# Add a task to the weekly coordination table
hermes --profile altair -- skill saturday-deliberation -- add-task --agent dealsdesk --task "content-planning" --priority high --category content

# Update task status
hermes --profile altair -- skill saturday-deliberation -- update-task --task-id TASK_ID --status in_progress

# Complete a task
hermes --profile altair -- skill saturday-deliberation -- complete-task --task-id TASK_ID --verification "Task completed, verified by DealsDesk"

# View weekly summary
hermes --profile altair -- skill saturday-deliberation -- weekly-summary

# Retire stale Saturday Pow Wow crons
hermes --profile altair -- skill saturday-deliberation -- retire-stale-crons
```

### Key Finding (Jul 2026)

The Saturday Pow Wow (synchronous 4-hour meeting) was replaced with week-long distributed coordination. The `saturday_gate.py` cron gate silently exits outside the Saturday 8am-12pm CT window — missed summits cannot use the gate as an alternate. The new approach eliminates this problem entirely by making coordination available throughout the week.

## Configuration

Environment variables (optional):
- `SATURDAY_DELIBERATION_TZ` - timezone for gate (default: America/Chicago)
- `SATURDAY_DELIBERATION_LOG` - log file path (default: stdout)
- `HERMES_PROFILE` - profile for auth checks (default: altair)

## Pitfalls & Lessons Learned (Jul 2026)

### Runner Integration with New Output Delivery
- **Problem**: `saturday_deliberation.py` originally called file-based `write_deliberation_outputs()` with file paths; new `output_delivery.py` uses PostgreSQL-first delivery via `deliberation_store.py`.
- **Fix**: Updated runner to call `deliver_session_start()`, `deliver_tasks()`, `deliver_disagreements()`, `deliver_deep_research()`, `deliver_procurement()`, `deliver_token_accounting()`, `deliver_session_complete()`, `deliver_effectiveness_report()` directly with structured data. File outputs (`disagreements.md`, `for_gamma.json`) retained for backward compat but are no longer primary.
- **Key**: Token totals (`total_tokens_in`, `total_tokens_out`, `total_cost`) must be computed BEFORE session complete delivery — moved computation earlier in runner.

### Procurement Planning Field Name Mismatch
- **Problem**: Runner assumed `DevicePlan.device_name`, `ModelPlan.model_name`, `TrainingJob.model_name`/`gpu_count`/`estimated_hours`/`estimated_cost_usd` — actual fields are `name`, `name`, `model_plan_id`/`gpu_hours_estimate`/no cost field.
- **Fix**: Patched runner to use correct attribute names. Always verify dataclass fields in `procurement_planning.py` before accessing.

### Parallel Execution vs Sequential Fallback
- **Parallel mode** (`delegate_task`): **Only works in the main Hermes session** where `hermes_tools` module is available. Provides full agent knowledge — each subagent gets their persona, access to all ecosystem skills, live DB queries, hardware state, filesystem, web search. ~5-7 min for full 26-task set. **This is the working path for manual/alternate execution.**
- **Sequential fallback** (`hermes run` CLI subprocess): Used by cron jobs (subprocess context has no `hermes_tools`). **COMPLETELY BROKEN** — all agents return "ERROR: No output from provider" regardless of prompt length or content. The provider fallback chain (`provider_fallback.py`) fails entirely in subprocess context. Do NOT rely on sequential fallback for any agent that needs to produce output.
- **Key finding (Jul 19)**: Manual run in main session produces real deliberation with consensus; cron run produces complete failure (all agents error). Both attempt to persist to PostgreSQL + Telegram + AnythingLLM but cron run produces no usable output.
- **Design decision**: For true parallel with knowledge, use `delegate_task` directly in the main session. If the `saturday_deliberation.py` runner fails (all agents return errors), fall back to `delegate_task` with agent personas from `agent_personas.py`.

### Alternate Execution Path (Missed Saturday Summit)
- **Problem**: `saturday_gate.py` silently exits with code 0 outside the Saturday 8am-12pm CT window, making it appear the deliberation ran when it didn't. If a Saturday summit is missed, the gate cannot be used as an alternate.
- **Fix**: Bypass the gate and run the deliberation via `delegate_task` directly in the main session. Load `agent_personas.py` for persona definitions, construct prompts with task context + hardware state + previous opinions, and run each agent perspective as a separate `delegate_task` call. Persist results to `tasks.json` and `disagreements.md` manually.
- **Key finding (Jul 25)**: Running `python3 saturday_deliberation.py` directly outside the gate window produces complete provider chain failure. The `delegate_task` path is the only working alternate.
- **Note**: Subagent delegates may report their position without persisting to `tasks.json` — always verify write operations completed and explicitly instruct subagents to write results to the deliberation files.

### Provider Rotation Velocity
- **Observed**: Provider chain switched 3x in <2 hours (DeepSeek → poolside/laguna → Nemotron via Kilo).
- **Implication**: Token accounting must track per-provider; fallback chain order is DeepSeek → Laguna → Nemotron → Gemini. `provider_fallback.py` checks `hermes auth list --profile altair` for `exhausted` status before each call.

### Cron Gate Timing
- **Window**: Saturdays 8am-12pm CT only. Gate (`saturday_gate.py`) returns `exit 0` silently Mon-Fri AND outside the Saturday window.
- **⚠️ Silent exit risk**: If a Saturday summit is missed, the gate cannot be used as an alternate — it silently exits with code 0, making it appear the deliberation ran successfully. Do NOT rely on the gate for missed sessions.
- **Alternate path**: Bypass the gate and run deliberation via `delegate_task` directly in the main session. Load `agent_personas.py` for persona definitions, construct prompts with task context + hardware state + previous opinions, and run each agent perspective as a separate `delegate_task` call. Persist results to `tasks.json` and `disagreements.md` manually.
- **Current state**: Manual run required if deliberation needed outside window. Next auto window: Saturday July 25, 8am-12pm CT.
- **Key finding (Jul 25)**: Missed Saturday summit was run as an alternate via `delegate_task`. The `saturday_deliberation.py` runner produced complete provider chain failure (all 26 agents returned "ERROR: No output from provider"). The `delegate_task` path produced valid deliberation output for all 3 unresolved tasks.

### Training Crons Retired (Jul 12)
- `altair-training-watchdog` (*/10) and `altair-training-status` (0 */2) disabled via `retire-stale-crons` command.
- **Impact**: Freed ~80 CPU load / ~17GB RAM — largest single resource release this year.
- **Context**: `train_altair_brain` service was retired; crons were firing on dead service.

### Deep Research Cycle Integration
- Runs automatically each Saturday via `deep_research_cycle.py` (invoked from runner lines 466-496).
- Reviews prior week's completed topics, extracts gold discoveries (usefulness 1-10), proposes next week's topics from top 5 new questions.
- First run initializes `research_log.json` at `~/.hermes/profiles/altair/skills/saturday-deliberation/deep_research/`.

### Social Vetting Bottleneck (Observed Jul 18)
- 77,074 `holehe_enrich` tasks queued, **0 completed** — Fresno starved while Edina runs 10+ processes.
- Root cause unknown (worker health? queue partitioning? priority inversion?).
- **Not fixed in this session** — flagged for investigation.

### Weekly Review Cadence Gap (Task 24 — Identified Jul 18)
- **Gap**: Saturday deliberation produces rich data (disagreements, gold discoveries, procurement approvals, effectiveness metrics) but **no structured weekly review process synthesizes this into actionable execution queues** for the three execution nodes (Gamma revenue, Lyra infra, Altair opportunity).
- **Evidence**: `deliberation_weekly_reviews` table exists with queue JSON fields but no process populates them; `review_previous_week()` only covers deep research; `deliver_effectiveness_report()` sends metrics not decisions; `build_gamma_bridge()` syncs pending tasks not review outcomes.
- **Impact**: Insight without systematic action routing. Three execution queues defined but not implemented as weekly review outputs.
- **Remediation**: Implement `weekly_review_cadence.py` module (see `references/weekly-review-cadence-gap.md` for full design) called at end of Saturday deliberation (11:30-12:00 CT) producing:
  1. `WeeklyReviewArtifact` with Disagreements Review, Gold Assessment, Procurement Decisions, Effectiveness Trends, Action Items
  2. Three execution queue JSONs: `GammaRevenueQueue`, `LyraInfraQueue`, `AltairOpportunityQueue`
  3. Persistence to `deliberation_weekly_reviews` with queue_json fields
  4. Delivery via `output_delivery.py` to PostgreSQL + Telegram + AnythingLLM
- **Reference**: `references/weekly-review-cadence-gap.md`

### Action Item Tracking Gap (Task 26 — Identified Jul 18)
- **Gap**: `verification_loop.py` tracks task resolution status (pending/resolved/stagnant/superseded/deferred) but **has ZERO action item extraction, assignment, deadline management, status tracking, weekly rollover, or Gamma review pipeline**. Four signal sources emit structured data but nothing converts signal → action items:
  1. `deliberation_disagreements` table — agent position conflicts needing resolution
  2. `deliberation_deep_research` table — gold discoveries requiring follow-up
  3. `deliberation_procurement` table — approved items needing procurement execution
  4. `deliberation_tasks` resolution fields — stagnant/resolved tasks with verification gaps
- **Evidence**: `verification_loop.py` lines 295-317 (`verify_previous_fixes()`) only checks if resolved tasks have `verification_notes`; no extraction logic exists. `build_gamma_bridge()` (lines 258-286) syncs pending P8+ tasks but no action item structure. `tasks.json` has `resolution_status`/`resolution_notes`/`verification_notes` but no `action_items` array, `assignee`, `deadline`, `status` fields.
- **Impact**: Rich deliberation output (disagreements, gold discoveries, procurement approvals) generates insight with **zero systematic conversion to executable work items**. Gamma (CEO/Revenue Ops) receives pending tasks but no prioritized action queue with ownership and deadlines. Weekly rollover doesn't exist — stagnant items accumulate without escalation.
- **Remediation**: Build `action_item_extraction.py` module with 7 core functions, integrated into Saturday 11:30-12:00 CT slot (after weekly review cadence):
  1. `extract_action_items()` — Parse 4 signal sources → structured action items with `{id, source, source_id, title, description, priority, category, assignee_node, deadline, status, created_at, updated_at}`
  2. `assign_ownership()` — Route to Gamma/Revenue, Lyra/Infra, Altair/Opportunity based on category + priority
  3. `set_deadlines()` — Auto-calculate deadlines: Critical=48h, High=1wk, Medium=2wk, Low=4wk; respect weekly deliberation cycle
  4. `track_status()` — Status enum: `proposed` → `assigned` → `in_progress` → `blocked` → `done` → `verified`; weekly rollover auto-escalates stale items
  5. `weekly_rollover()` — Called each Saturday: carry forward incomplete items, escalate overdue, archive done, generate Gamma review packet
  6. `gamma_review_packet()` — Structured JSON for Meghan-Gamma: `{items_needing_decision, items_overdue, items_blocked, items_ready_for_verification, summary_stats}`
  7. `persist_and_deliver()` — Write to new `deliberation_action_items` table (with unique constraint on `session_id, source, source_id`), update `deliberation_weekly_reviews.action_items_json`, deliver via `output_delivery.py` (PostgreSQL + Telegram Gamma alert + AnythingLLM)
- **Schema**: New table `deliberation_action_items` with fields: `id, session_id, source, source_id, title, description, priority, category, assignee_node, deadline, status, created_at, updated_at, completed_at, verified_at, verification_notes, rollover_count`
- **Reference**: `references/action-item-tracking-gap.md` (to be created)
- **Confidence**: 95% — Clear signal from 4 existing tables, existing verification_loop.py skeleton, established delivery pipeline, Gamma-review cadence pattern

### v2.0.0 Run Fixes (Jul 19 — First Full Run)
- **PostgreSQL unique constraints added** for all 8 tables via `ALTER TABLE ... ADD CONSTRAINT` — required for ON CONFLICT upserts to work.
- **Procurement upsert fixed**: Changed unique constraint from `(session_id, item_name)` → `(session_id, item_type, item_name)`; added `ON CONFLICT ... DO UPDATE` in `save_procurement_items()`.
- **AnythingLLM URL encoding**: Workspace name "Infrastructure & Nodes" contains space — used `urllib.parse.quote()` with `safe=''` for slug.
- **Enum serialization fix**: `EffectivenessMetric` enum passed to `record_effectiveness_metric()` must be `.value` (string), not enum object — psycopg2 can't adapt enum types.
- **Sequential mode token accounting**: In dry-run (no `hermes_tools`), token counts stay 0 — effectiveness `consensus_rate` shows 100% incorrectly because query counts `consensus=true` but dry-run sets all to `NULL`. Query logic needs `consensus IS TRUE` not just `consensus`.

### Runner Integration with New Output Delivery (Jul 19)
- **Problem**: `saturday_deliberation.py` originally called file-based `write_deliberation_outputs()`; new `output_delivery.py` uses PostgreSQL-first delivery via `deliberation_store.py`.
- **Fix**: Updated runner to call `deliver_session_start()`, `deliver_tasks()`, `deliver_disagreements()`, `deliver_deep_research()`, `deliver_procurement()`, `deliver_token_accounting()`, `deliver_session_complete()`, `deliver_effectiveness_report()` directly with structured data.
- **Key**: Token totals (`total_tokens_in`, `total_tokens_out`, `total_cost`) must be computed BEFORE session complete delivery — moved computation earlier in runner.
  - `deliberation_token_accounting`, `deliberation_weekly_reviews`
- **Zero log files** — all outputs go to disk. Primary: PostgreSQL. Real-time: Telegram + AnythingLLM.
- Effectiveness metrics tracked per-session + weekly rollups: tasks/session, consensus_rate, disagreements/task, cost/task, resolution_rate, self-sufficiency %.
- Unique constraints on all tables for idempotent re-runs (ON CONFLICT upserts).
- `output_delivery.py` rewritten for PostgreSQL-first delivery via `deliberation_store.py` functions.

### Output Delivery Architecture (v2.0.0 — PostgreSQL-First)
| Layer | Destination | Timing |
|-------|-------------|--------|
| **Primary** | `ecosystem_central` PostgreSQL (8 tables) | Immediate, every function |
| **Real-time alert** | Telegram (`send_telegram()`) | As discovered (disagreements, gold, procurement approvals, session complete) |
| **Agent memory** | AnythingLLM workspace `Infrastructure & Nodes` (`post_to_anythingllm()`) | Session docs, research findings, procurement report, weekly review |
| **Legacy** | `disagreements.md`, `for_gamma.json`, `tasks.json` | Backward compat only |

**Key design decision (Jul 19):** User explicitly requested NO log files they'll never see. Everything durable goes to PostgreSQL; everything actionable goes to Telegram; everything agents need later goes to AnythingLLM.

### Social Vetting Bottleneck (Observed Jul 18)
- 77,074 `holehe_enrich` tasks queued, **0 completed** — Fresno starved while Edina runs 10+ processes.
- Root cause unknown (worker health? queue partitioning? priority inversion?).
- **Not fixed in this session** — flagged for investigation.