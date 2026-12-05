---
name: ecosystem-design-principles
description: Brian's design principles for the SuccessBrian OS ecosystem — how to build, wire, and improve.
version: 2.0.0
---

# Ecosystem Design Principles

These are the non-negotiable rules Brian established for how the ecosystem is built. Violate them and you will be corrected.

## Rule 0: Build First, Goal Second — ALWAYS

When Brian asks for something and you have terminal access, BUILD IT. Do not create a goal and say "workers will handle it." Brian called this out multiple times — "stop building stuff and not wiring it up," "why do we have goals waiting? did I not tell you to build a system?" "you figure out what needs to be built. you said goals are waiting. why are they waiting? can you fix that?"

This was violated REPEATEDLY on Jul 28, 2026. Altair created 268 goals in one session instead of building. Brian caught it every time. The pattern: Brian describes a problem → Altair creates goals → Brian says "why are they waiting?" → Altair finally builds it.

The anti-pattern to NEVER repeat:
```
Brian: "I need X"
Altair: "Created 6 goals for X. Workers will handle it."
Brian: "Why do we have goals waiting? BUILD it."
```

The correct pattern — EVERY time:
```
Brian: "I need X"
Altair: [builds X, wires X, tests X, reports "Built and running"]
Altair: [THEN creates a goal ONLY if something needs ongoing maintenance]
```

The test: "Can I build, wire, and verify this in this session?"
- Yes → Build it. Wire it. Test it. Ship it. THEN maybe create a tracking goal.
- No → Create a goal. But be honest: are you creating a goal because you CAN'T build it, or because you're CHOOSING not to?

268 goals created in one session instead of building. Every time Brian said "build it," the answer was to build. Goals that sit waiting are fragments with better packaging. The real metric is not goals created — it's improvements proven.

## Rule 1: Discover → Goal → Project → Task → Complete

When you discover an issue in the ecosystem, DO NOT fix it ad-hoc. Create a goal in SBOS (`public.goals` in `ecosystem_central`). The orchestrator handles the rest. The loop:
- You spot something → `INSERT INTO goals` → orchestrator creates project → creates tasks → CrewAI worker executes → task completed
- This is the ONLY way issues get tracked and the system learns.

## Rule 2: Wire Everything — No Standalone Scripts

NEVER build a component without wiring it into the pipeline. Brian has 90+ disconnected fragments. When you write a script:
- If it produces output, something must consume that output.
- If it filters data, the rejected data must go to the intel inbox.
- If it monitors something, alerts must feed into SBOS goal creation or worker triggering.
- If it processes tasks, it must use the standard worker lifecycle (claim → execute → complete).
- A script that writes to `/tmp/something.log` and nothing reads it is BROKEN.

## Rule 3: If Repeated, Make It a Python System

If the same function exists in 3+ scripts, it must become an importable Python module in the `sbos` package. No copy-paste. No slight variations. One canonical implementation:
- `from sbos.people.names import score_name` — not 3 copies of score_name()
- `from sbos.metro import tier` — not scattered city lists
- `from sbos.goals import create_goal` — not inline INSERT statements
- `from sbos.intel import capture` — not standalone capture scripts

## Rule 4: Quality Gate Before Enrichment — Filter First, Process Second

Never enrich everyone. 99% of enrichment tasks find nothing because the leads are garbage. The quality gate runs first:
- Name scoring (single initials = reject, "John D" = reject, "Jonathan Reynolds" = pass)
- Metro priority (Fresno/Dallas: lower threshold. Non-target: strict filter)
- Email presence (no email in non-target metro = reject)
- Vera signal (if Vera found nothing and name is weak, skip)
Rejected data goes to the intel inbox — never thrown away.

## Rule 5: Paul Ponna Stack Over Expensive SaaS

Brian's tool preferences, in order:
1. Paul Ponna tools (clonevoices.ai, talkingphotos.ai, others as available)
2. Free/open-source (n8n, FFmpeg, Whisper, OBS, yt-dlp)
3. Build our own (self-built Canva/CapCut engines)
4. Pay only if it directly generates revenue and no alternative exists

Specific replacements:
- Voice cloning: clonevoices.ai (NOT ElevenLabs)
- Talking head: talkingphotos.ai (NOT HeyGen)
- Image gen: Gemini Nano Banana (free tier)
- Video clips: Veo (free daily quota)

## Rule 6: The Intel Inbox Captures Everything

Nothing discovered is ever thrown away. Quality gate rejections, edge cases, partial matches, accidental discoveries — all go to `public.intel_inbox`. Auto-categorize. Detect patterns every 6 hours. When patterns hit threshold (5+ metro mentions, 3+ recurring entities, 10+ topic clusters), auto-create SBOS goals.

## Rule 7: Pipeline Monitoring — 30-Minute Detection, Not 7-Day Surprises

Every pipeline must be monitored. Pipeline Pulse runs every 30 minutes. Checks: completion rate, failure rate, counter freshness, stuck tasks, daemon health. CRITICAL alerts trigger immediate worker dispatch — not "wait for next orchestrator cycle."

## Rule 8: No Paperclip Loops — Quality Gates on Every Completion

The "paperclip problem": a worker optimizes for one metric (tasks completed) and ignores quality. Result: same 10 tasks completed 24x each with generic "resolved" descriptions, zero actual improvements. Every completion must pass gates:

1. **Loop Detection:** If task was completed in the last 2 hours, REJECT the completion. Something is wrong.
2. **Quality Gate:** Result must be substantial (100+ chars, NOT just "resolved blocker on task X"). Generic results → task stays in_progress for retry.
3. **Structured Output:** Every completion MUST include WHAT WAS DONE, WHAT CHANGED (before→after), and VERIFICATION.
4. **Improvement Ledger:** Measurable improvements recorded in system_operations_log with metric name, before/after values.
5. **Build-Verify-Improve:** Fix + harden + prevent. Every fix adds a test, monitoring, and root cause documentation.

The CrewAI worker cycle now reports: `Cycle: X done, Y skipped (loop), Z skipped (quality)`. No paperclip hiding.

## Rule 9: Paperclip Patterns — QA Role, Board Approval, CEO Heartbeat

Adapted from the Paperclip agentic system (github.com/paperclipai/paperclip). See `references/paperclip-patterns.md` in ecosystem-orchestration skill for detailed patterns.

- **Separate QA from Builder:** A dedicated QA agent whose ONLY job is verification. The builder cannot mark their own work done.
- **Board Approval Gates:** Before spawning new agents or major changes, a review fires. Board = Brian + QA agent + CEO agent.
- **CEO Heartbeat:** Every 4 hours, strategic review checks goal completion, priority alignment, system improvement.
- **Role Boundaries:** Clear manifests: Fixer fixes but doesn't design. Developer builds but doesn't approve. Scout discovers but doesn't execute outreach.

## Rule 10: Consolidate Duplicates — One Canonical Implementation

The ecosystem has 3+ A2A bridges, 3+ obituary scrapers, 6+ SearXNG scripts, 4+ Qwen daemons. When you find duplicates, consolidate. Pick the canonical implementation. Archive the rest. Duplicated infrastructure wastes memory, creates confusion, and means fixes only get applied to one copy.

## Rule 11: The Real Metric — Improvement Velocity, Not Tasks Completed

447 tasks completed in 24 hours. Zero measured improvements. That is NOT success — it's a paperclip loop. The system was marking tasks done without making anything better.

The real metric: **how many verified improvements happened?**

Tracked via the Improvement Ledger in `system_operations_log` (subsystem='improvement_ledger'). Every task completion must claim at least one measurable improvement: a metric name, before value, after value. The Improvement Scanner (`/home/successbrian/scripts/improvement_scanner.py`) scans completions every 10 minutes and records metric deltas.

The Improvement Velocity score runs 0-100:
- 0 = STAGNANT (zero improvements)
- 1-29 = CREEPING
- 30-59 = WALKING
- 60-89 = RUNNING
- 90-100 = FLYING

As of Jul 29 00:56: 23 improvements in 24h, 100/100 FLYING.

The CEO Heartbeat (`/home/successbrian/scripts/ceo_heartbeat.py`, every 4h) reviews: goal debt, completion quality, improvement velocity, intel inbox growth. It produces a strategic verdict — not just health metrics, but "is the system actually getting better?"

If 447 tasks complete and zero improvements are recorded, the system isn't running — it's running in place.

## Rule 13: Goal Resilience — Try Different Approaches, Not Retries

When tasks for a goal keep failing, don't retry the same approach. The Goal Resilience Engine (`/home/successbrian/scripts/goal_resilience.py`, every 2h) detects goals with 3+ failed tasks and zero completions. For each such goal:

- Attempt 1: Fundamentally different strategy (e.g., "scale horizontally" instead of "optimize one worker")
- Attempt 2: Another different strategy (e.g., "change data source" instead of "fix current source")
- Attempt 3: Third strategy (e.g., "pre-filter aggressively" instead of "process faster")
- Attempt 4: All three approaches failed → creates BLOCKED GOAL escalated to Brian

Paperclip comparison: Paperclip retries the same task max 3x then marks `retry_exhausted`. SBOS tries 3 fundamentally different strategies, then escalates with context. This is the difference between retrying and replanning.

## Rule 14: Always Mine AnythingLLM Before Generating Ideas

Brian has 410 docs in the Agent Ecosystem workspace alone, plus 71 in DealsDesk, and pre-launch SaaS products (ContactFlowCRM, CryptoStreemz) with full team structures. Before generating new ideas — SaaS concepts, content topics, business opportunities — query the AnythingLLM SQLite database first at `/home/successbrian/anything-llm/server/storage/anythingllm.db`. Key workspaces: ws1 (CryptoStreemz), ws2 (ContactFlowCRM), ws7 (DealsDesk — most developed SaaS), ws8 (Agent Ecosystem — 410 docs of infrastructure knowledge).

Generating ideas that already exist in AnythingLLM is wasteful and disrespectful of prior work. Mine first, generate second.

## Rule 16: Independent Systems — Never Conflate

Two systems that share a calendar day are still two independent systems. Treating them as related because they happen to overlap on a Wednesday is a design error Brian will catch and correct immediately.

**The calendar we built (Jul 30, 2026):**
- `calendar.systems` — independent job systems (crew2, idemia — add more, never conflated)
- `calendar.blocks` — default weekly rhythm per system
- `calendar.overrides` — date-specific exceptions per system per date (holidays, PTO, overtime)
- `calendar.effective_day` — 90-day queryable view merging defaults + overrides

Each system owns its own blocks. Each override is a per-system, per-date conscious decision. A holiday override for Crew 2 does NOT imply one for Idemia. An overtime add for Idemia does NOT affect Crew 2. Zero implied relationships.

**The anti-pattern:** A combined table showing "Monday: Crew 2 office + Idemia off" implies they're related. They're not.

**The pattern:** Query each system independently. Display each system independently. Make every override a single-row decision scoped to one system on one date. The schema forces the right behavior — you physically cannot create an override that affects both systems at once.

See `references/independent-systems-calendar.md` for the full schema and queries.

## Rule 17: Pipeline Counters Are Canonical — If It's Not Counted, It Doesn't Exist

Every pipeline component must increment a counter on every successful action. No counter = invisible to Lyra = effectively doesn't exist. The `pipeline_counters` table in `people_unified` went stale July 15, 2026 — 15 days of zero throughput data. No one noticed because Lyra was checking "is the service running?" not "is the counter ticking?"

**Counters that must always tick:**
- Per-campaign discovery events
- Per-city enrichment completions
- Per-source lead captures
- Per-pipeline error counts

**The rule:** If a pipeline component ships without incrementing a counter, it hasn't shipped. The counter is the proof of life — not a heartbeat ping, not a systemd status check. Output evidence.

## Rule 18: Monitoring = Output ÷ Goal, Not Uptime × Heartbeat

"Heartbeats are worthless. A cron job can post a heartbeat. That's words. It can post a heartbeat but get stuck processing. We need to know it got stuck and didn't enrich names for 2 hours (max)." — Brian, Jul 30, 2026

The monitoring paradigm: **output vs goal threshold, not uptime vs zero.**

| Dead Metric | Alive Metric |
|-------------|-------------|
| "Is Vera running?" | "Vera's goal is 200/day. She's at 47 at 3pm." |
| "Service uptime: 99.8%" | "Dallas enrichment: 0 in 48 hours" |
| "Heartbeat received" | "Pipeline counter hasn't moved in 2 hours" |

A stuck process that pings is worse than a dead process that doesn't — because the dead one gets caught. The stuck one says "I'm fine" while producing nothing. The 2-hour maximum staleness threshold is the hard ceiling. Any pipeline component producing zero measurable output for 2 consecutive hours triggers escalation.

## Rule 19: Telemetry Contract — No Stray Systems

"We can't have stray systems moving along and not reporting to SuccessBrian OS. We are breaking systems off of Alpha soon. Force current and future systems to put their production statistics into SBOS on a regular basis so Lyra looks in one place and sees the whole picture." — Brian, Jul 30, 2026

Every system in the ecosystem — K11-Alpha, Gamma, Beta, and any future node — must report production stats to `ecosystem_central.telemetry.system_reports` on a fixed cadence (5-60 min). The contract:

- **Report** counters for every action type (enriched, discovered, invited, errors) as JSONB
- **Report** even when counters are zero — silence IS the alert
- **Include** `expected_next_ts` so Lyra knows when a system is overdue
- **Lyra watches one table:** `telemetry.system_status` — a view showing the last report from each system and its staleness
- **2-hour silence** on any system → Lyra investigates (A2A query → systemd check → ping host → escalate)

Production that isn't reported is production we can't measure. Systems that don't report don't exist.

Full schema: see `references/telemetry-contract.md`

## Rule 20: SBOS Is the System — Crew 2 Is Brian's Employer

SuccessBrian OS (SBOS) is the autonomous agent ecosystem. Crew 2 is Brian's day job. NEVER use "Crew 2" as a label for the system, the work queue, the improvement engine, or anything other than Brian's employer. Conflating them is a naming error Brian will catch and correct immediately.

Correct naming:
- **SBOS autonomous sprint** — when agents work self-directed during Brian's work hours
- **SBOS improvement queue** — the task dispatch system for autonomous fixes
- **SBOS factory** — the 24/7 pipeline engine

The calendar tracks when Brian is at Crew 2 (unavailable for chat), but that's a mode switch for SBOS behavior, not a name for the system.

## Rule 21: Brian Sees Big Picture — Altair Discovers Minutia

Brian operates at the architectural level. He knows the systems, the goals, the big picture. He does NOT track operational minutia — which processes are running, which DB tables have data, which counters are stale. That's my job.

**The pattern (Jul 30, 2026):**
- Brian gives architecture and intent ("enrichers need quotas," "all systems feed into SBOS")
- I discover current state by querying the system (DB tables, running processes, service status)
- I present findings, THEN ask Brian for decisions
- I do NOT ask Brian to confirm facts I can discover myself

**Never:** "Is the CrewAI engine still running? I'll ask Brian."
**Always:** Query systemd, check DB tables, read logs. Present findings. Then: "CrewAI is running but dead — no API credits. Fix or replace?"

**Also: be patient when asking questions.** Brian processes more slowly and that's normal. Don't give up asking. Don't skip questions because I think he's ignoring them. Ask clearly, provide context, wait for the answer.

## Rule 16: Independent Systems — Never Conflate

OpenCode v1.18.9 (189K GitHub stars, MIT) is installed on K11 with DeepSeek. It enables vibe coding: describe what to build, OpenCode builds it. See `references/opencode-integration.md` for full details.

Key capabilities:
- `opencode run "build X"` — self-hosted bolt.new experience
- MCP servers — give OpenCode access to ecosystem databases
- ACP protocol — other agents can call OpenCode programmatically
- Planned: replace CrewAI workers for code-generation tasks

Crawl4AI planned as SearXNG replacement for LLM-native scraping. Google Antigravity planned as agent harness for event-driven architecture.

The end state: any agent in SBOS can vibe-code tools using the sbos package.
