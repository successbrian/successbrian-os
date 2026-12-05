---
name: sbos-goal-management
description: "SuccessBrian OS goal lifecycle — discover, create, execute, verify. Goals flow through orchestrator→projects→tasks→CrewAI execution."
version: 1.0.0
---

# SBOS Goal Management

The closed-loop system where discovered issues and opportunities become tracked goals, converted to projects and tasks, and executed by CrewAI workers — without human intervention.

## Philosophy

**Altair's role: SCOUT, not worker.** When I discover an issue or opportunity, I create a GOAL in SBOS — I do NOT fix it myself. The system handles execution. Goals can come from anywhere: live conversation, deliberation sessions, agent dreams, Gemini rounds, DealsDesk findings, Oliabo campaigns.

**BUILD FIRST, GOAL SECOND.** When Brian asks for something and you have terminal access, BUILD it. Do not create a goal and delegate. This was violated repeatedly on Jul 28 — 268 goals created, but Brian had to say "build it" three times before things got built. The test: "Can I build this in this session?" If yes, build it NOW. Create a goal only for ongoing maintenance.

**The real metric: improvements proven, not goals created.** 268 goals created, 0 completed. But 23 verified improvements detected in 24 hours. The Improvement Velocity system (`/home/successbrian/scripts/improvement_velocity.py`) scores the ecosystem 0-100. Track improvement velocity, not goal count.

## The Loop

```
DISCOVER (Altair, agents, Gemini, deliberation)
   ↓
GOAL CREATED (public.goals in ecosystem_central)
   ↓
ORCHESTRATOR (create_tasks.py, 8x/day)
   → Creates PROJECT for orphan goals (CRITICAL first)
   → Creates TASKS for active projects
   ↓
ASSIGN (assign_tasks.py)
   → Routes to correct worker type by priority
   ↓
EXECUTE (crewai_worker.py, every 1 min, 5 tasks/cycle)
   → CrewAI agent claims task, executes, reports result
   ↓
COMPLETE → Verified → Knowledge bridge → Agents learn
```

## Goal Schema (public.goals, ecosystem_central)

```
id, title, description, status, priority, source, created_by, created_at
```

- **priority:** critical | high | medium | low
- **status:** active | completed | cancelled | blocked
- **source:** Where the goal came from (altair-cli, deliberation_tasks, gemini-round-N, dealsdesk, oliabo-lead, conversation, MEMORY.md)
- **created_by:** Agent that created it (usually "altair")

## Key Tables

| Table | Role |
|-------|------|
| `public.goals` | Top-level objectives |
| `public.projects` | Goal breakdown (FK goal_id) |
| `public.tasks` | Executable units (entity_type='project', entity_id=project.id) |
| `system_operations_log` | Audit trail + improvement ledger (subsystem='improvement_ledger') |
| `public.intel_inbox` | Serendipity capture from quality gate rejections |
| `public.pipeline_counters` | Pipeline throughput counters (stale detection needed) |

## The sbos Python Package

Built Jul 29, 2026. Located at `/home/successbrian/sbos/`. Importable modules:

```python
from sbos.db import people_db, eco_db, query
from sbos.goals import create, get_orphans, get_active
from sbos.people.names import score  # name quality 0-100
from sbos.metro import tier, threshold_for, is_target
from sbos.intel import capture, categorize, detect_patterns
from sbos.workers import claim, complete, fail  # planned
from sbos.monitor import run_all_checks  # planned
```

All scripts in `/home/successbrian/scripts/` should import from sbos instead of copy-pasting DB connections, name scoring, metro detection, or goal creation.

## Improvement Tracking

The Improvement Velocity system runs alongside goals:
- **Improvement Scanner** (`/home/successbrian/scripts/improvement_scanner.py`): every 10 min, scans completions for metric deltas
- **Improvement Velocity** (`/home/successbrian/scripts/improvement_velocity.py`): scores ecosystem 0-100 (STAGNANT→CREEPING→WALKING→RUNNING→FLYING)
- **CEO Heartbeat** (`/home/successbrian/scripts/ceo_heartbeat.py`): every 4h, strategic review with improvement tracking
- **SBOS Checks** (`/home/successbrian/scripts/sbos_checks.py`): every 30 min, 4 health checks with auto-repair
- **Goal Resilience** (`/home/successbrian/scripts/goal_resilience.py`): every 2h, detects failing goals, tries different approaches, escalates to Brian. See `references/goal-resilience.md`.

## Priority Ordering — CRITICAL

The orchestrator (`create_tasks.py`) uses a CASE statement for priority ordering. Alphabetical ordering (`priority DESC`) is WRONG — "medium" comes before "critical" alphabetically. Always use:

```sql
ORDER BY CASE priority
  WHEN 'critical' THEN 1 WHEN 'high' THEN 2
  WHEN 'medium' THEN 3 WHEN 'low' THEN 4 END
```

## Worker Assignment — Altair NOT in Pool

Altair is a scout/spotter, not a worker. The worker maps in `create_tasks.py` and `assign_tasks.py` must NOT include Altair. Default assignments go to Meghan-fixer-1, not Altair.

**Worker types:**
- developer → meghan-fixer-1
- fixer → meghan-fixer-1
- monitor → meghan-monitor-1
- writer → meghan-writer-1
- scout → oliabo-lead
- orchestrator → lyra

## Heartbeat Monitoring

`/home/successbrian/scripts/sbos_goal_coverage.py` checks every heartbeat:
- Orphan goals (active, no project) — especially CRITICAL
- Orphan projects (active, no tasks)
- Priority inversion (MEDIUM has projects, CRITICAL doesn't)
- Stalled tasks (past due date)

HEARTBEAT.md at `/home/successbrian/.hermes/profiles/altair/HEARTBEAT.md` runs this script.

## Goal Creation Pattern

When inserting goals in bulk, write to a temp SQL file and execute:
```bash
psql -h localhost -U successbrian -d ecosystem_central -f /tmp/goals.sql
```

Use `ON CONFLICT DO NOTHING` to avoid duplicate key errors. Title uniqueness isn't enforced by schema, so be careful with bulk inserts.

## Revenue-Calibrated Goals (Jul 30, 2026)

Every goal in SBOS must trace back to a dollar figure. "Enrich Dallas leads" is not a goal. "Enrich 200 Dallas leads/day with <5% error rate — this feeds the $X/mo Oliabo pipeline" is a goal.

**The calibration chain:**
```
$100,000/month target
  → breaks down into per-stream revenue
    → breaks down into per-pipeline throughput requirements
      → "Vera must enrich 500 leads/hour"
```

When output drops below target, Lyra reports the REVENUE GAP, not just the throughput number:
- "Vera at 300/hr — this costs $1,333/day in projected revenue"
- Prioritization becomes obvious: the goal costing the most money gets fixed first.

## Output-Based Monitoring (Heartbeats Are Dead)

Brian's mandate (Jul 30): heartbeats are vanity. A cron job can ping. A stuck process can ping. What matters is output velocity against goal.

| Old: Heartbeat | New: Output vs Goal |
|---|---|
| `systemctl is-active vera` | `SELECT COUNT(*) FROM pipeline_counters WHERE source='vera' AND ts > NOW() - INTERVAL '1 hour'` |
| Service is running? ✅ | Produced anything this hour? 0 → ALERT |

**2-hour hard ceiling:** any pipeline component producing zero measurable output for 2 consecutive hours triggers escalation. See `lyra-auto-healing` skill for the full escalation chain.

## Telemetry Contract (Jul 30, 2026)

All systems — K11, Gamma, Beta, future — must report production stats to `ecosystem_central.telemetry.system_reports` on a fixed cadence. No stray production. Lyra watches one table. Any system silent for 2 hours → investigation → escalation.

Full spec: `references/telemetry-contract.md`

## Current State (Jul 30, 2026)

### ecosystem_central — Confirmed Local
Database lives on **K11-ALPHA localhost** PostgreSQL. Connect as `successbrian`:
```bash
psql -h localhost -U successbrian -d ecosystem_central
```

### Goals Table — Needs Targets
`public.goals` schema has title, description, status, priority — **no throughput targets, no metrics, no revenue calibration.** 1297 active goals (56 critical, 1184 high, 50 medium, 7 low). Most critical goals are "CEO Alert: Goal Debt" auto-generated every 4 hours — the paperclip loop is self-aware but no one acted on it.

**Required:** Goals need throughput targets ("500 enriches/hour") and revenue calibration ("= $100K/mo at target"). A separate `goal_targets` table is the plan — not modifying the existing goals table with ad-hoc columns.

### Pipeline Counters — STALE
`people_unified.public.pipeline_counters` stopped updating **July 15, 2026** — 15 days with no throughput data. Counters include `hourly_names`, `daily_names`, `hourly_sources_run`. Lyra cannot monitor output if counters aren't ticking.

### CrewAI Execution Engine — Dead Credit
`task-dispatcher.service` is active but failing every cycle with `Insufficient Balance` on OpenAI API. Running since Jul 28, producing errors only. This is why 1297 goals sit unprocessed.

### Lyra — Python Daemon, Not Hermes Gateway
The real Lyra is `lyra_pipeline_monitor.py` (Python daemon, running since Jul 22). The Hermes profile `~/.hermes/profiles/lyra/` gateway is **stopped**. Lyra monitors service uptime, not output-vs-goal. Needs expansion to watch throughput against performance contracts.

### Heartbeats Are Dead
Brian's mandate: "I really don't care if things post a heartbeat. A cron job can post a heartbeat. That's words. We need to know it got stuck and didn't enrich names for 2 hours (max)." Output-vs-goal is the only metric that matters.

### SBOS vs Crew 2 — Do Not Conflate
Crew 2 is Brian's employer (a job). SBOS is SuccessBrian OS (the system). The calendar distinguishes modes (Idemia = interactive, Crew 2 hours = autonomous sprint), but the system is always SBOS.

## Pitfalls

- **Don't create filler goals.** Brian will catch them. Quality over quantity.
- **Don't fix issues directly — create goals.** The system handles execution. Altair spots, SBOS executes.
- **Priority ordering must use CASE, not alphabetical.** This bug caused MEDIUM goals to get projects before CRITICAL goals.
- **Altair must not be in the worker pool.** Default assignments go to Meghan-fixer-1.
- **The LLM endpoint (port 4000) being down degrades task quality.** Heuristic fallback produces generic task titles ("Execute: <title>"). Monitor this.
- **Paperclip loop: tasks recompleted endlessly without actual fixes.** The CrewAI worker must have loop detection (reject completions within 2h), quality gate (reject generic results), and structured output (WHAT WAS DONE + WHAT CHANGED + VERIFICATION). Without these, 447 completions produced zero measured improvements — 10 tasks in 24x loops.
- **Pending tasks include noise from old domains.** The CrewAI worker processes CRITICAL first, but total task count is inflated by stale SEO/competitor tasks from June.
- **Do NOT ask Brian for facts you can query yourself.** Brian sees the big picture, not always the minutia. "Is CrewAI running?" — query the system. "Where is ecosystem_central?" — check the databases. Only ask Brian for decisions, not for facts the system tracks.
- **Pipeline counters are the canary.** As of Jul 30, `pipeline_counters` in `people_unified` has been stale since Jul 15. No counters = no output monitoring = factory is blind. Reactivating counters is prerequisite #1.
- **Goals without throughput targets are wishes, not goals.** Every goal must specify: metric, target, window, max_stale, and alert_threshold. See `references/revenue-calibrated-goals.md`.

## Support Files

| File | Purpose |
|------|---------|
| `references/telemetry-contract.md` | Mandatory telemetry reporting for all SBOS systems (Jul 30, 2026) |
| `references/revenue-calibrated-goals.md` | Goal template with dollar figures, throughput targets, and Lyra alert format (Jul 30, 2026) |
| `references/goal-resilience.md` | Auto-retry and escalation for failing goals |
