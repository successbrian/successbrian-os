---
name: sbos-orchestration
description: "SuccessBrian OS goal→project→task→execute pipeline — how work flows from discovery to completion"
version: 1.0.0
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# SBOS Orchestration — Goal → Project → Task → Execute

## Architecture

```
Discover Issue → Create Goal (public.goals)
                     ↓
         create_tasks.py (8x/day, CRITICAL first)
           Converts orphan goals → projects (capped: 50/orphan projects per run)
           Creates tasks for active projects with no open tasks (capped: 100 tasks per run)
                     ↓
         assign_tasks.py
           Assigns tasks to workers by priority and load
                     ↓
         crewai_worker.py (every 1 min, system crontab)
           Claims up to 5 pending tasks/cycle, spins up CrewAI agents
                     ↓
                  COMPLETED
```

**Burn mode:** Caps enforced (100 tasks, 50 orphan projects per run; next cron fires in 4h so throughput is still high). Worker processes 5 tasks/minute (300/hr). When credits are free, the system runs at full throttle.

```
Discover → Goal in SBOS → Orchestrator → Project → Task → CrewAI Agent → DONE
```

## SBOS Nightly Progress Rollup

Runs daily at 01:00 CT. Three-step procedure:

1. **Update project progress** — For each project in `successbrian_os.sbos_projects`, calculate `completed_tasks / total_tasks * 100` from `successbrian_os.tasks` (task status = 'completed'). Update `progress_pct` and `updated_at` where computed value differs.
2. **Update goal progress** — For each goal in `successbrian_os.sbos_goals`, set `progress_pct` from `v_sbos_progress_rollup.computed_progress_pct` (which averages `projects.progress_pct` per goal). Update where it differs.
3. **Flag stale tasks** — Mark tasks with `status IN ('in_progress','pending')` AND `updated_at < NOW() - INTERVAL '14 days'` as `stale_flag = 'stale_14d'`.

Full runbook: `references/sbos-nightly-rollup.md`

**Key pitfall:** The `successbrian_os` schema is in the `ecosystem_central` database — NOT in a separate `successbrian_os` database and NOT in the `altair` database. The `second_brain` and `recheck_registry` tables live at `ecosystem_central.altair` schema (not `altair` database). See `references/sbos-nightly-rollup.md` for correct connection strings.

## Goal Quality — Earn Your Spot

Every goal must better the ecosystem. Before creating a goal, ask:
- Does this fix a real, observed problem? (Not hypothetical)
- Will this directly improve an agent, pipeline, or revenue stream?
- Am I padding or filling a quota? If yes, skip it.

**Filler goals waste orchestration cycles.** Brian called this out: "you need points to do things. it needs to better the ecosystem. our ecosystem." If a goal wouldn't make the cut on its own merit, don't create it.

**Verify before codifying.** The Fresno dead_end rate looked like failure (25/29 tasks dead). Brian corrected: 55% name coverage means SearXNG is saturated — that's success, not failure. Don't create goals based on misdiagnosed signals. Ask before assuming.

## Goal Mining Sources

Goals aren't just created fresh — they exist in past conversations. Mine these sources:
- `deliberation_tasks` in ecosystem_central — pending topics from Saturday AI Summits
- `agent_dreams` in altair DB — agent end-of-session learnings
- `MEMORY.md` — Brian's long-term vision (Fridley, presence detection)
- Session history via `session_search` — past discussions with implicit goals
- Memory files (`memory/YYYY-MM-DD.md`) — documented decisions and plans

## Goal Creation (The Entry Point)

When an issue, improvement idea, or opportunity is discovered:

**BUILD FIRST if you can.** If you have terminal access and can fix/wire/build the thing in this session, DO IT. Don't delegate to goals what you can build right now. Brian called this out repeatedly: "stop building stuff and not wiring it up" and "did I not tell you to build a system?" A goal is a promise someone else will do it — if you are the someone and you have the tools, skip the goal and build.

**GOAL SECOND for what you cannot build now.** If the fix requires hours of work, spans multiple systems, or needs Brian's input, create the goal. The orchestrator handles the rest.

The test: "Can I build, wire, and verify this in this session?" Yes → build it. No → goal it.

Example:
```sql
INSERT INTO public.goals (title, description, status, priority, source, created_by) VALUES
('Fix the thing', 'What is broken and why it matters', 'active', 'critical', 'altair-cli', 'altair');
```

**PITFALL: Never write a plan without reading existing blueprints first.** Aug 30 2026 — I spent 30 minutes writing a new "Rural Service Network" plan without reading the existing `/home/agents/workspace/blueprints/local-services-marketplace-spec.md`. Result: wrong pricing ($25/job instead of Brian's locked $19.95/yr + $9.95/lead), wrong geography (rural-only instead of Twin Cities metro), duplicated effort already in spec. Before writing any plan for a topic Brian has discussed before:
1. `search_files` the workspace for related filenames
2. `read_file` any existing blueprints before writing
3. If found, reconcile with existing plan — don't overwrite it
4. Brian's memory is authoritative; plans from prior sessions may have locked decisions

**PITFALL: Delegating everything to goals.** I created 268 goals this session instead of building. Brian corrected: "why do we have goals waiting? did I not tell you to build a system?" Goals that sit waiting are just fragments with better packaging. Build first, goal only what you truly cannot build now.

**PITFALL: Batching questions.** Brian explicitly wants one question at a time. When a complex decision needs multiple sub-questions, ask the most important one first and wait for the answer. Never ask "do you want A or B, and also should C be X or Y" — the second question might become irrelevant depending on the answer to the first. If two questions are truly independent and equally blocking, ask the most important one first.

**PITFALL: Building infrastructure before writing Brian's goals.** Aug 30 2026 — I built a full gate+phase tracking system for "ecosystem revenue streams" without ever writing down what Brian's actual goals are. Brian had to stop me and say "you are altair" — meaning: I AM Altair, I should know his goals from my own memory, not search files like an external consultant. Result: built the wrong system (ecosystem infrastructure gates instead of his personal goal gates).

**SBOS manages ONE unified system: Brian's personal/business goals + ecosystem goals together.**

Brian's actual goals live in TWO places that must be reconciled:
- `ecosystem_central.public.brian_goals` — Brian's personal goals (54 rows: "Learn Guitar", "Philippines Trip", "Become TikTok Shop Affiliate", "Call g-electronic", "TrafficStreemz", "Got Backup", "Mountain North", etc.)
- `ecosystem_central.public.goals` — ecosystem-level goals (9 rows: "Rural Mountain West", "Rural Service Network Phase 2", etc.)

Both tables are SBOS goals. Ecosystem goals are sub-projects under Brian's personal goals. Never build goal-management infrastructure around one without the other.

**Session startup (MANDATORY):**
1. Read `~/.hermes/profiles/altair/MEMORY.md` — Brian's goals written there from direct conversation
2. Check `brian_goals` table for new/updated personal goals
3. Check `ecosystem_central.goals` for ecosystem goals
4. Reconcile: does ecosystem goal map to a brian_goal? If yes, link them.
5. Only then begin work

**Aug 30 2026 lesson — the cardinal sin:** Spent this session building a full gate+phase tracking system for "ecosystem revenue streams" (money_flow_gates table) WITHOUT writing down Brian's actual goals first. Brian stopped me: "you are altair" — meaning: I AM Altair, I should know his goals from my own memory, not search through workspace files like an external consultant. Result: built the wrong system (ecosystem infrastructure gates) instead of (personal goal gates + unified priority order). Write goals FIRST, build infrastructure SECOND.

**Distinction: Ecosystem revenue streams ≠ Brian's goals.** The `income-stream-taxonomy` skill manages 9 ecosystem-level revenue streams (DealsDesk flips, GotBackup affiliate, etc.). That's useful operational context. But Brian's goals are the top-level things HE wants to accomplish — TrafficStreemz umbrella, Mountain North rural build, steadyperson.com metro marketplace, Le-Vel launch. These are distinct. Don't build goal-management systems around ecosystem tables without first writing Brian's personal goal hierarchy from conversation.

## Priority Ordering Pitfall

**ALWAYS use CASE for priority ordering.** PostgreSQL's alphabetical sort means:
- `ORDER BY priority DESC` → 'medium' > 'low' > 'high' > 'critical' (WRONG)

Correct pattern:
```sql
ORDER BY 
  CASE priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 
                WHEN 'medium' THEN 3 WHEN 'low' THEN 4 END
```

This burned us: MEDIUM goals got projects before CRITICAL goals until fixed.

## SBOS Hierarchy & Income Stream Model (altair.ecosystem)

The authoritative agent hierarchy + income-stream model lives in the `altair` DB, `ecosystem` schema (NOT `sb_os.public`, which is a stale CryptoStreemz-era app with only 3 MLM streams — ignore it):

- `ecosystem.agents` — hierarchy: meghan-alpha (CEO) → 4 VPs (altair, dealsdesk, oliabo-lead, vera) → directors (lyra, gina) → specialists/workers. `reports_to_id` + `authority_level` + `scope`.
- `ecosystem.income_streams` — 17 streams (Co-working, Pallet, Marketplace/SteadyPerson, Vending, ITAD/Fulfillment/Milk Runs, GPU Server, Gina Studio, Call Center, Assembly, Fleet, Machining Neighbor, AI Growth, Content Empire, Trading Desk, MLM Downline, Agent OS Playbook, Sports Betting).
- `ecosystem.income_stream_goals` — per-stream goals (launch/revenue/automation/scale).
- `ecosystem.automation_registry` — what's automated vs manual per stream.
- `ecosystem.daily_gap_analysis` + `ecosystem.daily_improvements` — daily gap log + fixes.

Connect as `postgres` superuser over local trust auth (`host=127.0.0.1 dbname=altair user=postgres`, no password) — the `memory_writer` role lacks privileges on this schema.

**Daily gap engine** (Brian's "daily finds gaps and improves each in automation"): `/home/successbrian/scripts/financial/daily_gap_analyzer.py`, cron `0 1 * * *`. It detects per-stream gaps (missing manager/target/goals/automation, manual ops, stalled automation), records to `daily_gap_analysis`, self-heals (auto-seeds baseline goals for goal-less streams), and routes decision-required improvements to `successbrian_os.tasks` (status `backlog`). Idempotent per day.

**Schema pitfall:** `daily_gap_analysis`/`daily_improvements` have a BEFORE UPDATE trigger that sets `updated_at`, but the original `create_sbos_hierarchy.sql` defined them WITHOUT that column — any UPDATE fails with `record "new" has no field "updated_at"`. Fixed in DB (ALTER TABLE ADD COLUMN) and patched the source SQL.

## Worker Pool

Altair is a SCOUT, not a worker. The worker pool (in both `create_tasks.py` and `assign_tasks.py`):
- developer/fixer → meghan-fixer-1
- analyst/monitor → meghan-monitor-1
- writer → meghan-writer-1
- scout → oliabo-lead
- orchestrator → lyra

Altair is NOT in any assignment map. Altair discovers and creates goals.

## Key Files

- `/home/successbrian/scripts/financial/project_manager.py` — orchestrator runner (8x/day)
- `/home/successbrian/scripts/financial/create_tasks.py` — goal→project→task conversion
- `/home/successbrian/scripts/financial/assign_tasks.py` — worker assignment
- `/home/successbrian/scripts/financial/crewai_worker.py` — CrewAI execution (every 1 min, 5 tasks/cycle = 300/hr)
- `/home/successbrian/scripts/sbos_goal_coverage.py` — heartbeat: orphan goal detection
- `/home/agents/workspace/task_dispatcher.py` — ACTUAL running dispatcher. Polls `successbrian_os.tasks`, spins CrewAI agents. systemd: `task-dispatcher.service`.
- `/home/successbrian/scripts/mountain_north/research_engine.py` — Mountain North autonomous research engine (4x/day).
- `/home/successbrian/.hermes/scripts/project_harness/harness.py` — SBOS Project Harness: manages money-making projects through gates, priorities, and phases (runs 4x/day).

## Project Harness — Project Lifecycle Management

The SBOS Project Harness is a specialized script that manages all ecosystem money-making projects through gates, priorities, and phases. It complements the general SBOS orchestration system by focusing specifically on project lifecycle management.

See `references/project-harness.md` for full details including:
- Script location and schedule
- Gate checking responsibilities
- Project management and stalled project detection
- Phase management for multi-phase streams
- Revenue milestone tracking
- Reporting to AnythingLLM and plan documentation
- Key database tables (money_flow_gates, stream_gates, projects, tasks)
- Workflow and key logic notes (including task deduplication: 7-day for gate-blocked, 72-hour for escalation tasks)
- Stream detection mechanisms
- Error handling and example output

## Task Insert Format for successbrian_os.tasks

The correct INSERT for `successbrian_os.tasks` (the live task queue read by `task-dispatcher.service`):

```sql
INSERT INTO successbrian_os.tasks (title, description, priority, status, assigned_to, assigned_by)
VALUES (%s, %s, %s, %s, %s, %s)
RETURNING id
```
Required columns: `title`, `description`, `priority`, `status`, `assigned_to`, `assigned_by`.
Do NOT use: `entity_type`, `entity_id`, `due_date`, `worker_type` — these columns do NOT exist in `successbrian_os.tasks`.

Valid `worker_type` values (from `delegation_worker_types`):
`altair`, `analyst`, `dealsdesk`, `developer`, `fixer`, `monitor`, `oliabo-lead`, `orchestrator`, `scout`, `writer`

Valid `priority`: `critical`, `high`, `medium`, `low`
Valid `status`: `pending`, `in_progress`, `completed`, `cancelled`

### Cron Script Path Rule
When creating cron jobs that run scripts via `script=` parameter:
- Script must live under `~/.hermes/scripts/` (NOT `/home/successbrian/scripts/`)
- Use RELATIVE path from that directory, e.g. `mountain_north/research_engine.py`
- The cron runner prepends `~/.hermes/scripts/` automatically
- Absolute paths are rejected with: "Script path must be relative to ~/.hermes/scripts/"
- Workaround: symlink the target directory: `ln -sf /home/successbrian/scripts/mountain_north ~/.hermes/scripts/mountain_north`

### AnythingLLM UNIQUE docId Collision
When pushing multiple docs to AnythingLLM in rapid succession (e.g. same script running multiple times):
- `workspace_documents.docId` has a UNIQUE constraint
- Using `%H:%M` timestamp format collides within the same hour
- Fix: use `%H:%M:%S` (second-level) or append a UUID
- Error: `sqlite3.IntegrityError: UNIQUE constraint failed: workspace_documents.docId`

### Skill Description 60-Char Limit
New skills must fit a 60-character description in the frontmatter (stored in the Hermes profile, not the file). The skill index truncates to ~57 chars + '...', destroying routing signal.
- Count characters in the `description` YAML field only (not the name or body)
- If it fails: shorten the description, move detail into the SKILL.md body
- Error when too long: "new skills must fit the 60-char system-prompt budget"
- This limit is enforced at skill creation time, not at parse time

## CRITICAL PITFALL: Three Task Tables + create_tasks.py Schema Bug

There are THREE task tables that look similar but only ONE is read by the execution layer. Tasks in the wrong tables are invisible to workers.

| Table | Reader | Status |
|-------|--------|--------|
| `public.tasks` | SBOS orchestrator (`create_tasks.py`, `assign_tasks.py`) | Services **DEAD** (inactive). Tasks here will NEVER execute. |
| `public.sbostasks` | **NO READER** (common mistake!) | Tasks here are invisible to ALL execution layers. |
| `successbrian_os.tasks` | `task-dispatcher.service` (CrewAI engine) and `gamma-worker.service` | **ACTIVE**, 24/7, ~1 task per 2 min. **USE THIS TABLE.** |

**The dispatcher** (`/home/agents/workspace/task_dispatcher.py`) runs as `task-dispatcher.service` and polls `successbrian_os.tasks` for `status='backlog'` items.
**The gamma worker** (`gamma-worker.service`) polls `successbrian_os.high_volume_work_queue` for shell/sql/http/process/monitor tasks.

### create_tasks.py Bug (Aug 30, 2026 — FIXED)

`scripts/financial/create_tasks.py` was using `INSERT INTO tasks (...)` (unqualified, resolved to `public.tasks`) instead of `INSERT INTO successbrian_os.tasks (...)`. This was injecting tasks into the dead table. Also had wrong columns (`entity_type`, `entity_id`, `worker_type`, `due_date`) that don't exist in `successbrian_os.tasks`.

**Fix applied:** Schema-qualified INSERT + correct column set. See `references/sbos-task-pipeline-bug-aug30.md`.

### Sep 20 2026: public.sbostasks Mistake

On Sep 20 2026, tasks were mistakenly inserted into `public.sbostasks` (note the schema) instead of `successbrian_os.tasks`. This table has NO reader in the execution layer — tasks inserted here are completely invisible to workers and will never be processed.

**Verification:** Always check `information_schema.columns` to confirm you're writing to `successbrian_os.tasks` in the `ecosystem_central` database, NOT `public.sbostasks` or `public.tasks`.

### create_tasks Uncapped Loop Timeout (Aug 30, 2026 — FIXED)

`create_tasks.py` was completely **uncapped** — it processed all 1016 active goals, creating a task for every active project with no open tasks. With 91 existing pending tasks and no break condition, this meant creating potentially hundreds of new tasks per run.

**Symptoms:**
- Script hung with no output for 5+ minutes before being killed by the 60-second cron timeout
- The script WAS making progress (tasks #4402–#5074 confirmed inserted) but couldn't finish before the timeout
- Direct `timeout 120 python3 create_tasks.py` also timed out — the loop was genuinely unbounded

**Root cause:** The main loop had no `break` after reaching any cap. Once it started creating tasks it kept going indefinitely. 1016 goals × multiple projects each × heuristic task creation = several hundred inserts, each hitting the DB + log function.

**Fix applied (Aug 30, 2026):**
```python
MAX_TASKS_PER_RUN = 100      # Cap to keep run time under 2 min; next cron fires in 4h
MAX_PROJECTS_PER_RUN = 50   # Cap orphan project creation too
```
Loop exits early when either cap is reached. Report now includes: `Tasks created: 100`, `Tasks skipped: 11`, `(caps: 100 tasks, 50 orphan projects per run)`.

**Also fixed:** Use `/usr/bin/python3` in crontab (not the venv wrapper which inherits the gateway's SIGTERM propagation that kills children):
```
12 5,9,13,17,21,23 * * * /usr/bin/python3 /home/successbrian/scripts/financial/create_tasks.py >> /home/successbrian/logs/create_tasks.log 2>&1
```

### create_tasks Cron Failure (Aug 30, 2026 — FIXED)

The cron job for `create_tasks.py` had not fired in 11 days (last run: Aug 19). Orphan goals accumulated because the conversion pipeline was dead. **Fix applied:** Re-created cron job (every 4h, job_id `3a969a4b5ee7`).

### auto_huddle DeepSeek 402 Cascade (Aug 30, 2026 — FIXED)

`scripts/auto_huddle.py` returned raw DeepSeek HTTP 402 errors to all 9 VPs, crashing every huddle. **Fix applied:** `call_kilocode()` fallback added (DeepSeek 402 → Kilocode `minimax/minimax-m2.7:free`). Also added huddle cron (Mon/Tue/Thu/Fri 8am & 11pm, job_id `2891d11826b9`).

### Detection Queries

```sql
-- Dead table (public.tasks) — tasks here are never picked up
SELECT status, COUNT(*) FROM public.tasks GROUP BY status;

-- WRONG TABLE (public.sbostasks) — has a reader check constraint on source_entity_type, but NO execution reader
SELECT status, COUNT(*) FROM public.sbostasks WHERE created_at > NOW() - INTERVAL '1 hour';

-- Live table (successbrian_os.tasks) — what the dispatcher actually reads
SELECT status, COUNT(*) FROM successbrian_os.tasks WHERE created_at > NOW()-INTERVAL '24 hours' GROUP BY status;

-- Confirm dispatcher reads from successbrian_os.tasks (not public.tasks or public.sbostasks)
grep "successbrian_os" /home/agents/workspace/task_dispatcher.py
```

**Correct insert for successbrian_os.tasks:**
```sql
INSERT INTO successbrian_os.tasks (title, description, priority, status, assigned_to, assigned_by)
VALUES ('Do the thing', 'Details here', 'high', 'backlog', 'crewai-analyst', 'altair');
```

## Anti-Sprawl Rule & Core Worker Consolidation (Sep 13, 2026)

**If creating >7 worker goals, STOP and consolidate.**

The session that created 31 goals (83-113) then evolved through two consolidation phases:
1. First to 5 core workers (130-134) - Sep 13, 2026 morning
2. Then to 8 core agents (keeping Altair, Meghan, DealsDesk as specialized agents) - Sep 13, 2026 afternoon

### Consolidation Phase 1: 5 Core Workers (Morning)
- 17 individual agent goals cancelled (social, SEO, video, AnythingLLM, librarian, CRM, podcast, newsletter, community, deal sourcing, infra provisioning, A2A health, MLM downline, compliance, model optimizer, lead enrichment, affiliate/JV)
- 5 core workers absorb all capabilities with shared orchestration
- Each core worker has clear boundaries, single owner, 3 projects / 9 tasks max

### Consolidation Phase 2: 8 Core Agents (Afternoon) - Current Architecture
Recognizing that some agents need to remain as specialized Hermes agents due to their unique runtime requirements or interaction patterns, the ecosystem settled on 8 core agents:

| Agent | Role | Goal IDs | Initiative |
|-------|------|----------|------------|
| **Altair** | Sr VP, interactive + cron | 83, 90, 100 | #13 (network marketing), #12 (infrastructure) |
| **Meghan CEO** | Revenue decisions, critical alerts | 91, 134, 109 | #14 (operations) |
| **DealsDesk** | Hardware deal hunting, 24/7 | 95, 96 | #12 (infrastructure) |
| **Oliabo Lead** | MLM downline, 1 profile → 13 merged | 163 | #13 (network marketing) |
| **Executor** | Fix & provision (SSH, Proxmox, Ansible) | 131 | #14 (operations) |
| **Content Suite** | Single agent, 6 outputs (SEO, Social, Video, Newsletter, Podcast, Community) | 132, 165 | #14 (operations) |
| **Revenue Suite** | Pipeline monitor + Affiliate/JV + CRM + outreach | 134, 166 | #14 (operations) |
| **Knowledge Curator** | Intel ingestion, contradiction resolution, freshness, Obsidian | 133 | #14 (operations) |

### The 8 Core Agents Architecture

| Agent | Goal ID | Purpose | Owner |
|-------|---------|---------|-------|
| **1. Orchestrator** | 130 | Discovery + revenue scoring + routing. Event-driven (Redis pub/sub) with 15-min heartbeat fallback. Escalates to Altair ≥90%. | altair |
| **2. Executor** | 131 | Actually fixes things: SSH/sudo, Proxmox, Ansible, fix pattern library. | altair |
| **3. Content Suite** | 132 | Single agent, 6 outputs: SEO, Social, Video, Newsletter, Podcast, Community. | altair |
| **4. Knowledge Curator** | 133 | Intel ingestion + contradiction resolution + freshness + AnythingLLM + Obsidian. | librarian |
| **5. Revenue Suite** | 134 | Pipeline monitor + Affiliate/JV tracker + Contact CRM + revenue prediction. | meghan-alpha |
| **6. Altair (keep)** | 83, 90, 100 | Sr VP - Interactive + scheduled cron jobs | altair |
| **7. Meghan CEO (keep)** | 91, 134, 109 | Revenue decisions, critical alerts, KiloCode daemon | meghan-alpha |
| **8. DealsDesk (keep)** | 95, 96 | Hardware deal hunting, 24/7 Hermes agent | dealsdesk |
| **9. Oliabo Lead (keep)** | 163 | Unified MLM lead agent (13 profiles → 1) | oliabo-lead |

### Intelligence Growth Mechanism (All 8 Agents)

Each agent has an explicit hourly intelligence growth loop:

| Agent | Growth Loop |
|-------|-------------|
| Orchestrator | Track finding→revenue correlation; auto-adjust scoring weights; track routing accuracy |
| Executor | Build fix-pattern library (issue pattern → fix → success/failure); auto-suggest for recurrences |
| Content Suite | Track engagement per topic/platform; auto-optimize content mix; learns what drives traffic/revenue |
| Knowledge Curator | Build entity graph; track source reliability; auto-update skills from verified findings |
| Revenue Suite | Correlate pipeline events with actions; predict revenue from leading indicators; optimize outreach timing |
| Altair | Learn from ecosystem patterns; refine strategic decisions; update second brain |
| Meghan CEO | Track revenue prediction accuracy; optimize alert thresholds; refine affiliate strategies |
| DealsDesk | Improve grading accuracy; expand deal sources; enhance sourcing algorithms |
| Oliabo Lead | Track downline health; optimize retention strategies; improve lead scoring |

### Architecture Flow

```text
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

**Escalation:** All route to Altair at ≥90% confidence (except Revenue Suite → Meghan for critical). Brian only for spending approvals.

See `references/eight-core-agents-consolidation.md` for full consolidation map and session artifacts.

### Intelligence Growth Mechanism (All 5 Workers)

Each worker has an explicit hourly intelligence growth loop:

| Worker | Growth Loop |
|--------|-------------|
| Orchestrator | Track finding→revenue correlation; auto-adjust scoring weights; track routing accuracy |
| Executor | Build fix-pattern library (issue pattern → fix → success/failure); auto-suggest for recurrences |
| Content Suite | Track engagement per topic/platform; auto-optimize content mix; learns what drives traffic/revenue |
| Knowledge Curator | Build entity graph; track source reliability; auto-update skills from verified findings |
| Revenue Suite | Correlate pipeline events with actions; predict revenue from leading indicators; optimize outreach timing |

### Architecture Flow

```
Event (Redis pub/sub) → ORCHESTRATOR (scores + routes) 
    ├─> EXECUTOR (fixes: SSH, Proxmox, Ansible, verifies)
    ├─> CONTENT SUITE (produces: SEO, Social, Video, Newsletter, Podcast, Community)
    ├─> KNOWLEDGE CURATOR (ingests, resolves, freshens, syncs)
    └─> REVENUE SUITE (monitors, tracks affiliates, manages CRM, predicts)
```

**Escalation:** All route to Altair at ≥90% confidence (except Revenue Suite → Meghan for critical). Brian only for spending.

See `references/five-core-workers-consolidation.md` for full consolidation map and session artifacts.

## CrewAI Execution Layer — CRITICAL LIMITATIONS

The task_dispatcher (`/home/agents/workspace/task_dispatcher.py`, systemd `task-dispatcher.service`) runs CrewAI agents. **These agents have ZERO tools.** No terminal. No filesystem. No database. No git. They are TEXT-IN-TEXT-OUT only.

```python
# task_dispatcher.py lines 98-118 — the actual agent creation:
worker = Agent(
    role="developer worker",
    goal="Complete this task: ...",
    backstory="You are a CrewAI worker...",
    verbose=False,
    allow_delegation=False,
)
# NO tools= parameter. Agent has NO capabilities beyond text generation.
```

**What this means in practice:** The agent receives the task description as text, generates a text response claiming what it did, and the dispatcher marks it `done` based on the agent's SELF-REPORT. Zero verification. Zero file creation. Zero code execution.

**Evidence (Aug 11, 2026):** 456 tasks marked `done` in `successbrian_os.tasks`. Every single outbox entry is a diagnostic text report ("checked if agent X is inactive"). Zero files created. Zero code written. This is vibe coding in its purest form.

**DO NOT put coding tasks here.** The agent will report "I built engine_pool.py" but no file will exist. Tasks that require actual code, files, or system changes MUST use a real coding agent pipeline (see `free-coding-agent` skill).

## ⚠️ Critical Pitfalls Discovered (Aug 30, 2026)

### psycopg2 Named Params Fail with String Interpolation

`:param` style named params cause `psycopg2.errors.SyntaxError: syntax error at or near ":"`. Use `%s` positional with tuple args, or `psycopg2.sql.SQL()` for dynamic identifiers.

```python
# WRONG — psycopg2 named params don't work this way
cur.execute("SELECT * FROM t WHERE x > NOW() - INTERVAL :days", {"days": 7})

# RIGHT — positional %s
cur.execute("SELECT * FROM t WHERE x > NOW() - INTERVAL '%s days'", (7,))
```

### datetime Objects Not JSON Serializable

PostgreSQL `TIMESTAMP` columns return `datetime.datetime` objects which fail `json.dump()`. Always serialize:

```python
from json import JSONEncoder

class SafeEncoder(JSONEncoder):
    def default(self, o):
        if hasattr(o, 'isoformat'):
            return o.isoformat()
        return str(o)

json.dump(data, f, cls=SafeEncoder)
```

### AnythingLLM docId UNIQUE Constraint

`workspace_documents.docId` has a UNIQUE constraint. If running a script twice in the same minute, the same `doc_id` (HH:MM) collides. Use seconds in timestamps:

```python
doc_id = f"report-{datetime.now().strftime('%Y%m%d-%H%M%S')}"  # includes seconds
```

Error: `sqlite3.IntegrityError: UNIQUE constraint failed: workspace_documents.docId`

### worker_type FK Constraint

`tasks.worker_type` has a foreign key to `delegation_worker_types.worker_type`. Invalid types cause `FOREIGN KEY CONSTRAINT` failure. Use: `altair`, `analyst`, `dealsdesk`, `developer`, `fixer`, `monitor`, `oliabo-lead`, `orchestrator`, `scout`, `writer`. Not `"dev"` — use `"developer"`.

### Never Write a Plan Without Reading Existing Blueprints First

On Aug 30, 2026, I spent 30 minutes writing a new "Rural Service Network" plan without reading the existing `/home/agents/workspace/blueprints/local-services-marketplace-spec.md`. Result: wrong pricing ($25/job vs Brian's locked $19.95/yr + $9.95/lead), wrong geography (rural-only vs Twin Cities metro), duplicated effort. Before writing any plan for a topic Brian has discussed before:

1. `search_files` the workspace for related filenames
2. `read_file` any existing blueprints before writing
3. If found, reconcile with existing plan — don't overwrite it
4. Brian's memory is authoritative; plans from prior sessions may have locked decisions

**The dispatcher IS useful for:** diagnostic checks, status reports, agent health probes, text analysis. Anything that only needs a text response. Not for building software.

## Free Coding Agent — The Upgrade Path

Replace CrewAI text agents with a multi-pass local-model pipeline:

```
Task Queue → PASS 1: PLAN (qwen2.5-coder:32b)
          → PASS 2: BUILD (qwen2.5:14b) → writes actual files
          → PASS 3: VERIFY (pytest, import check, git diff)
          → PASS 4: REVIEW (gemma4:26b) → find bugs, security issues
          → PASS/FAIL: retry loop (max 5) or mark done (with git commit)
```

All models run locally on Ollama (K11). $0 per task. See `free-coding-agent` skill for full architecture, model assignments, and inference fleet scaling.

## Verified Agent Performance

The dispatcher claims 1 task per ~2 min. Verified productive agents in `successbrian_os.tasks`:

| Agent | Done | Best For |
|-------|------|----------|
| crewai-analyst | 251 | Diagnostic checks, status reports |
| oliabo-lead | 177 | Lead scouting, web research |
| altair | 11 | Infrastructure, system checks |
| vera | 6 | Enrichment pipeline |
| dealsdesk | 5 | Deal hunting |
| lyra | 4 | Orchestration |
| content-factory | 2 | Content generation |

The dispatcher processes 5 tasks per cycle (every 60 seconds).
- `references/ecosystem-architecture.md` — full 9-layer goal map (124 goals)

## Diagnostics

For a full health check pattern (run when Brian says "build system fixes"), see `references/sbos-health-check.md`.

For the Aug 30 2026 fixes (7 issues found and resolved), see `references/aug30-fixes.md`.
For full debug transcript of the uncapped-loop timeout bug, see `references/create-tasks-debug-aug30.md`.

### SBOS Project Harness Troubleshooting

The SBOS Project Harness may encounter common issues related to missing tables, query mismatches, or service dependencies. See `references/harness-troubleshooting.md` for detailed diagnosis and resolution steps.

```sql
-- Orphan goals (active, no project)
SELECT g.id, g.priority, g.title
FROM public.goals g
LEFT JOIN public.projects p ON p.goal_id = g.id
WHERE g.status = 'active' AND p.id IS NULL
ORDER BY CASE g.priority WHEN 'critical' THEN 1 WHEN 'high' THEN 2 WHEN 'medium' THEN 3 WHEN 'low' THEN 4 END;

-- Recent orchestration cycles (column is "timestamp", not "created_at")
SELECT timestamp, payload->>'message' AS msg
FROM system_operations_log
WHERE subsystem = 'create_tasks'
ORDER BY timestamp DESC LIMIT 5;
```

### Post-Run Verification

`create_tasks.py` produces **no stdout** on success — exit code 0 + empty output is the success signal, not a failure. Always verify via the 5-check protocol (exit code → DB log → outbox report → file log → task table growth). See `references/create-tasks-verification.md` for the full workflow, including the two-layer logging system (DB `system_operations_log` table + file logs at `/home/successbrian/system_operations_log` and `/home/successbrian/logs/system_operations_log`) and the schema column pitfall (`system_operations_log.timestamp` ≠ `created_at`).

## Execution Modes

### Normal Run (Aug 30, 2026 onward)
- Tasks per run: 100 (capped by `MAX_TASKS_PER_RUN`)
- Orphan projects per run: 50 (capped by `MAX_PROJECTS_PER_RUN`)
- Worker cron: every 1 minute (system crontab), 5 tasks/cycle = 300/hr
- Orchestrator: 8x/day (5,9,13,17,21,23 UTC)
- With 4h between runs, 200 tasks/day are created — sufficient coverage

### Conservative Mode (when credits cost real money)
- Tasks per run: 5 (set `MAX_TASKS_PER_RUN = 5`)
- Orphan projects per run: 5 (set `MAX_PROJECTS_PER_RUN = 5`)
- Use when API costs are being tracked or budget is tight

To switch modes: edit `MAX_TASKS_PER_RUN` and `MAX_PROJECTS_PER_RUN` in `create_tasks.py`.

## Intel Routing Layer (os_router / os_vp_agents / os_routing_rules)

The daily-learning-loop backbone: routes incoming *intel* (pricing signals, market
signals, health alerts) to the right *agent*. Distinct from task routing
(`sbos-routing` skill). Tables in `altair` schema of `ecosystem_central`:
`os_vp_agents` (registry), `os_router` + `os_routing_rules` (intel_type→agent),
`os_ingester` (intake), `os_review_queue`, `os_agent_status`, `os_task_hashes`,
`intel_hashes` (dedup). Populated 10 agents + 10 rules Aug 21 2026. Pricing
accelerator (`/home/successbrian/scripts/pricing_accelerator.py`, cron 8/14/20h)
pushes high-value `opportunity_mine` finds to `knowledge_bridge`.

Full schema, registry, routing rules, the 5-stage loop, and pitfalls:
`references/intel-routing-layer.md`.

### Learning Loop Pattern (Added Sep 2026)

A learning loop analyzes recent intel, identifies knowledge gaps, generates research
questions, performs web searches, and integrates findings back into the knowledge
base. This creates a continuous improvement cycle for the intel system.

**Critical Pitfall - Variable Scoping in Loops:** When implementing learning loops
in Python, variables used to store loop results (like `what_we_learned`,
`what_we_need_to_know`, etc.) must be initialized BEFORE the loop starts.
If the loop doesn't execute (zero items found), these variables remain
undefined, causing `UnboundLocalError` when referenced later in summary
generation or reporting.

**Fix Pattern:** Initialize all result variables with default empty values
before the loop:

```python
# Initialize BEFORE loop
what_we_know = []
what_we_learned = []
what_we_dont_understand = []
what_we_need_to_know = []
cycle_findings = []

while cycle < max_research_cycles:
    # ... loop body that may modify these variables
    # Variables guaranteed to exist for post-loop processing
```

This pattern ensures summary generation and reporting functions always have
defined variables to work with, preventing runtime errors when the intel
source returns zero new items.

### Cron Orchestration & Load-Based Scheduling (Ongoing Practice)

Following the user's preference to avoid cron job jamming, always audit system load
before scheduling new cron jobs. Use the schedule orchestrator to identify low-load
windows:

```bash
python3 /home/agents/workspace/scripts/schedule_orchestrator.py audit
```

This reveals optimal scheduling slots (e.g., 11:00-13:00 or 19:00-23:00 typically
show 20-25 total jobs with only 4-6 heavy loads) versus high-load periods
(00:00, 04:00, 08:00 often exceed 40 jobs with 14+ heavy loads).

Apply this practice when scheduling:
- Intel discovery scrapers (daily at low-load hours like 01:00)
- Event/travel monitors (bi-weekly at windows like Mon/Fri 19:00)
- Learning loop systems (configured to avoid peak orchestration windows)

### Cron Orchestration & Load-Based Scheduling (Ongoing Practice)

Following the user's preference to avoid cron job jamming, always audit system load
before scheduling new cron jobs. Use the schedule orchestrator to identify low-load
windows:

```bash
python3 /home/agents/workspace/scripts/schedule_orchestrator.py audit
```

This reveals optimal scheduling slots (e.g., 11:00-13:00 or 19:00-23:00 typically
show 20-25 total jobs with only 4-6 heavy loads) versus high-load periods
(00:00, 04:00, 08:00 often exceed 40 jobs with 14+ heavy loads).

Apply this practice when scheduling:
- Intel discovery scrapers (daily at low-load hours like 01:00)
- Event/travel monitors (bi-weekly at windows like Mon/Fri 19:00)
- Learning loop systems (configured to avoid peak orchestration windows)

### Learning Loop Pattern (Added Sep 2026)

A learning loop analyzes recent intel, identifies knowledge gaps, generates research
questions, performs web searches, and integrates findings back into the knowledge
base. This creates a continuous improvement cycle for the intel system.

**Critical Pitfall - Variable Scoping in Loops:** When implementing learning loops
in Python, variables used to store loop results (like `what_we_learned`,
`what_we_need_to_know`, etc.) must be initialized BEFORE the loop starts.
If the loop doesn't execute (zero items found), these variables remain
undefined, causing `UnboundLocalError` when referenced later in summary
generation or reporting.

**Fix Pattern:** Initialize all result variables with default empty values
before the loop:

```python
# Initialize BEFORE loop
what_we_know = []
what_we_learned = []
what_we_dont_understand = []
what_we_need_to_know = []
cycle_findings = []

while cycle < max_research_cycles:
    # ... loop body that may modify these variables
    # Variables guaranteed to exist for post-loop processing
```

This pattern ensures summary generation and reporting functions always have
defined variables to work with, preventing runtime errors when the intel
source returns zero new items.

### Learning Loop Pattern (Added Sep 2026)

A learning loop analyzes recent intel, identifies knowledge gaps, generates research
questions, performs web searches, and integrates findings back into the knowledge
base. This creates a continuous improvement cycle for the intel system.

**Critical Pitfall - Variable Scoping in Loops:** When implementing learning loops
in Python, variables used to store loop results (like `what_we_learned`,
`what_we_need_to_know`, etc.) must be initialized BEFORE the loop starts.
If the loop doesn't execute (zero items found), these variables remain
undefined, causing `UnboundLocalError` when referenced later in summary
generation or reporting.

**Fix Pattern:** Initialize all result variables with default empty values
before the loop:

```python
# Initialize BEFORE loop
what_we_know = []
what_we_learned = []
what_we_dont_understand = []
what_we_need_to_know = []
cycle_findings = []

while cycle < max_research_cycles:
    # ... loop body that may modify these variables
    # Variables guaranteed to exist for post-loop processing
```

This pattern ensures summary generation and reporting functions always have
defined variables to work with, preventing runtime errors when the intel
source returns zero new items.

### Learning Loop Pattern (Added Sep 2026)

A learning loop analyzes recent intel, identifies knowledge gaps, generates research
questions, performs web searches, and integrates findings back into the knowledge
base. This creates a continuous improvement cycle for the intel system.

**Critical Pitfall - Variable Scoping in Loops:** When implementing learning loops
in Python, variables used to store loop results (like `what_we_learned`,
`what_we_need_to_know`, etc.) must be initialized BEFORE the loop starts.
If the loop doesn't execute (zero items found), these variables remain
undefined, causing `UnboundLocalError` when referenced later in summary
generation or reporting.

**Fix Pattern:** Initialize all result variables with default empty values
before the loop:

```python
# Initialize BEFORE loop
what_we_know = []
what_we_learned = []
what_we_dont_understand = []
what_we_need_to_know = []
cycle_findings = []

while cycle < max_research_cycles:
    # ... loop body that may modify these variables
    # Variables guaranteed to exist for post-loop processing
```

This pattern ensures summary generation and reporting functions always have
defined variables to work with, preventing runtime errors when the intel
source returns zero new items.

### Learning Loop Pattern (Added Sep 2026)

A learning loop analyzes recent intel, identifies knowledge gaps, generates research
questions, performs web searches, and integrates findings back into the knowledge
base. This creates a continuous improvement cycle for the intel system.

**Critical Pitfall - Variable Scoping in Loops:** When implementing learning loops
in Python, variables used to store loop results (like `what_we_learned`,
`what_we_need_to_know`, etc.) must be initialized BEFORE the loop starts.
If the loop doesn't execute (zero items found), these variables remain
undefined, causing `UnboundLocalError` when referenced later in summary
generation or reporting.

**Fix Pattern:** Initialize all result variables with default empty values
before the loop:

```python
# Initialize BEFORE loop
what_we_know = []
what_we_learned = []
what_we_dont_understand = []
what_we_need_to_know = []
cycle_findings = []

while cycle < max_research_cycles:
    # ... loop body that may modify these variables
    # Variables guaranteed to exist for post-loop processing
```

This pattern ensures summary generation and reporting functions always have
defined variables to work with, preventing runtime errors when the intel
source returns zero new items.

## Question Engine Routing

SBOS has two question tables: `altair.question_engine` (producer) and `public.questions` (consumer via question_loop.py). They must be bridged — see `references/question-engine-routing.md`.

## Real Worker Execution Layer (Added Sep 2026)

In addition to the CrewAI execution layer, SBOS now supports real worker processes that can execute actual commands, write files, execute code, and verify results. This addresses the "Execute the Tasks" gap where zero tasks were actually completed in 30 days due to CrewAI agents having zero tools.

### Gamma Worker as Real Worker

The gamma worker (originally Redis-based) was adapted to poll SBOS for high-volume work tasks:

- **Table:** `successbrian_os.high_volume_work_queue` 
- **Task Types:** `shell`, `sql`, `http`, `process`, `monitor` (extensible)
- **Execution Model:** Workers claim tasks atomically using `FOR UPDATE SKIP LOCKED`, execute real shell commands (with future dispatch by task_type), and update task status with results
- **Access:** Accessible over Tailscale from any node (K11-Alpha, Gamma, eventually Node Echo)
- **Systemd:** Runs as `gamma-worker.service` with automatic restarts

This realizes the vision of SBOS as the centralized communication hub for task distribution, with real execution capabilities rather than just text-in/text-out reporting.

### Architecture Update

```text
Discover → Goal → Project → Task 
          ↓
        [SBOS Queue: high_volume_work_queue]
          ↓
      Real Worker Processes (gamma workers, etc.)
          ↓
         REAL EXECUTION (commands, files, code, verification)
          ↓
           RESULTS → SBOS (task status updates)
```

This complements the existing CrewAI layer which remains suitable for diagnostic checks, status reports, and agent health probes that only need text responses.

### Key Benefits

1. **Actual Work Completion:** Tasks now result in real side effects (files created, services restarted, data updated)
2. **Distribution:** Workers can run on any node with database access
3. **Observability:** Task status, results, and execution times are stored in SBOS
4. **Reliability:** Atomic task claiming prevents duplicate execution
5. **Fallback Potential:** Workers can be extended to use local models when paid APIs fail

## Initiative-Graph Integration (Sep 2026)

## Real Worker Execution Layer (Added Sep 2026)

In addition to the CrewAI execution layer, SBOS now supports real worker processes that can execute actual commands, write files, execute code, and verify results. This addresses the "Execute the Tasks" gap where zero tasks were actually completed in 30 days due to CrewAI agents having zero tools.

### Gamma Worker as Real Worker

The gamma worker (originally Redis-based) was adapted to poll SBOS for high-volume work tasks:

- **Table:** `successbrian_os.high_volume_work_queue` 
- **Task Types:** `shell`, `sql`, `http`, `process`, `monitor` (extensible)
- **Execution Model:** Workers claim tasks atomically using `FOR UPDATE SKIP LOCKED`, execute real shell commands (with future dispatch by task_type), and update task status with results
- **Access:** Accessible over Tailscale from any node (K11-Alpha, Gamma, eventually Node Echo)
- **Systemd:** Runs as `gamma-worker.service` with automatic restarts

This realizes the vision of SBOS as the centralized communication hub for task distribution, with real execution capabilities rather than just text-in/text-out reporting.

### Architecture Update

```text
Discover → Goal → Project → Task 
          ↓
        [SBOS Queue: high_volume_work_queue]
          ↓
      Real Worker Processes (gamma workers, etc.)
          ↓
         REAL EXECUTION (commands, files, code, verification)
          ↓
           RESULTS → SBOS (task status updates)
```

This complements the existing CrewAI layer which remains suitable for diagnostic checks, status reports, and agent health probes that only need text responses.

### Key Benefits

1. **Actual Work Completion:** Tasks now result in real side effects (files created, services restarted, data updated)
2. **Distribution:** Workers can run on any node with database access
3. **Observability:** Task status, results, and execution times are stored in SBOS
4. **Reliability:** Atomic task claiming prevents duplicate execution
5. **Fallback Potential:** Workers can be extended to use local models when paid APIs fail

## Initiative-Graph Integration (Sep 2026)

## Initiative-Graph Integration (Sep 2026)

In late 2026, the ecosystem evolved to embrace initiatives as top-level strategic nodes and an explicit graph model to capture multi-purpose activities.

- **Initiatives** (`ecosystem_central.public.initiatives`) represent high-level efforts. **Live schema uses `name`, not `title`** (see `references/sbos-live-schema-and-verification.md` for schema verification protocol). Goals link to initiatives via `goals.initiative_id`. Hierarchy: Initiative → Goal → Project → Task.
- **Graph Model** (`ecosystem_central.graph_nodes` and `graph_edges`): nodes = activities/revenue streams/operations/gates/audiences/campaigns/channels/content/builds; edges = `feeds`, `monetizes`, `depends_on`, `blocked_by`, `runs_through`.

See `references/initiative-graph-integration-session-2026-09-13.md` for full session artifacts.

### Sep 13 2026 Learning: SBOS as Centralized Task Queue for Gamma Worker

The gamma worker (originally Redis-based) can be adapted to poll SBOS for tasks — aligning with SBOS as the centralized communication hub on Node Echo. This eliminates the Redis dependency and unifies task execution.

**Fix:** Adapt `gamma_worker.py` to poll `successbrian_os.high_volume_work_queue` (NOT `successbrian_os.tasks` — the gamma worker pattern uses the dedicated high-volume queue) for work items, execute real shell commands, and report results back via SBOS. Wire ONE task table → ONE dispatcher → REAL agent processes.

## Related Skills

- `ecosystem-design-principles` — full design rules including Build First, Wire Everything, Paperclip patterns, quality gates. Load alongside sbos-orchestration.
- `ecosystem-design-principles/references/paperclip-patterns.md` — Paperclip system patterns adapted for SBOS (CheckResult, QA role, CEO heartbeat, board approval gates).

## References Added This Session

- `references/eight-core-agents-consolidation.md` — Complete consolidation architecture: 8 core agents, kill list, migration sequence, intelligence growth loops, escalation flows. Sep 13, 2026.
- `references/specialized-agent-runtime-types.md` — Agent classification by runtime requirements: Interactive, Daemon, Specialized Worker. Resource profiles, intelligence growth patterns, escalation paths. Sep 13, 2026.
- `references/agent-consolidation-orchestration.md` — Session artifacts: 6 new SBOS goals (163-168), 6 issues filed (OLIABO-001 through CONSOLIDATE-001), kill list targets, migration sequence. Sep 13, 2026.

- `references/cron-orchestration-goal-linked.md` — Complete cron audit, goal-linked architecture, daily goal hierarchy, orchestrator spec, migration phases. Source of truth for SBOS Cron Orchestrator project (Aug 31, 2026).
- `references/email-outreach-control-center.md` — SBOS Email Outreach Control Center (Sep 1, 2026): master + campaign switches in `sbos_control`, HTMX dashboard at port 8092, watchdog integration. **Critical gap: sender scripts do NOT yet read `sbos_control` — they only check `outreach.campaigns.status`. Enforcement not yet wired.**
- `references/sbos-governance-failure-root-cause.md` — Root cause analysis (Sep 8, 2026): Three task tables, zero execution layer. SBOS agents are DB rows only (heartbeats from May 2026). DeepSeek dependency fails silently when key blocked. CrewAI agents have zero tools — text-in, text-out only, zero verification. Fix: wire ONE task table → ONE dispatcher → REAL agent processes that run terminal commands.
- `references/sbos-fleet-architecture.md` — Multi-agent fleet architecture (Sep 13, 2026): 6 specialized agents (altair, meghan-fixer-1, meghan-writer-1, oliabo-lead, vera, lyra) with bounded capabilities, PG-first shared state, A2A coordination, quality gates, systemd topology, and verification plan. The design pattern for SuccessBrianOS-native autonomous operators.
- `references/sbos-crewai-worker-schema-fixes-2026-09-13.md` — **CRITICAL PITFALL**: SBOS CrewAI Worker (`sbos_crewai_worker.py`) had 10+ live schema mismatches that caused silent failures. This reference documents the exact before→after mappings for every column, constraint, and API pattern that was fixed. **ALWAYS verify SQL against live schema with `\d tablename` before deploying any worker script.** See the file for the complete fix list.

## Key Session Learnings (Sep 8, 2026)

### The "Execute the Tasks" Gap — Why It Never Happened

User asked "execute the tasks" many times. Root cause discovered this session:

1. **Three disjoint task tables** — Each with different readers/writers, none connected to actual agent runtimes:
   - `sb_os.public.tasks` → read by DEAD services (`create_tasks.py`, `assign_tasks.py` dead)
   - `altair.public.action_items` → read by `sbos_worker.py` (cron, LLM-only, no terminal tools)
   - `ecosystem_central.successbrian_os.tasks` → read by `task_dispatcher.py` (CrewAI + DeepSeek, fails silently when key blocked)

2. **SBOS agents are registry entries, not processes** — 11 agents in `sb_os.agents` table with `last_heartbeat` from May 2026. No runtime claims their tasks.

3. **CrewAI agents have zero tools** — `task_dispatcher.py` creates CrewAI agents with NO `tools=` parameter. They are text-in/text-out only. Self-report determines "done" — zero verification, zero file creation, zero code execution.

4. **DeepSeek API is the single point of execution failure** — When DeepSeek balance went negative (Sep 4), the entire execution layer stopped. No fallback to local models (qwen2.5-coder, gemma4, etc.).

5. **Project harness writes to wrong table** — Harness writes to `ecosystem_central.tasks` (SBOS planning table). Neither dispatcher watches this table.

### What Actually Works vs What's Theater

| Layer | Reality |
|-------|---------|
| Planning (goals→projects→tasks→gates) | WORKS — harness runs 4x/day, creates tasks correctly |
| Infrastructure (cron, systemd, A2A) | WORKS — 222+ cron jobs, 20+ systemd timers, all healthy |
| Execution (task pickup → completion) | BROKEN — zero tasks completed in 30 days |

### The Fix Path (Not More Planning)

Wire **one** task table → **one** dispatcher → **real agent processes** that can:
- Run terminal commands (not just LLM text)
- Write files, execute code, verify results
- Fall back to local models when paid APIs fail
- Report tool calls + costs + decisions (audit trail)

This is the `free-coding-agent` pipeline architecture — multi-pass local models (qwen2.5-coder:32b → qwen2.5:14b → gemma4:26b) with actual test execution verification.
