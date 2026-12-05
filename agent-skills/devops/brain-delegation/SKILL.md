---
name: brain-delegation
description: Multi-brain delegation architecture — routing, verification, provider escalation, discrepancy tracking
category: devops
tags: delegation, multi-brain, verification, escalation, discrepancy
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Brain Delegation Architecture

## When to use this skill
When coordinating work across specialized brains (coding, scraping, research), verifying delegated results, escalating to external providers, or tracking discrepancies between sources.

## Architecture: Three-Brain System

```
Altair (Gemma 4 12B) — orchestrator, infrastructure, coordination
├── Coding Brain (Qwen 3.6 27B) — code fixes, DB resilience, API integration, training scripts
├── Scraping Brain (Qwen 2.5 7B) — web scraping, data extraction, enrichment, Instagram
└── Research Brain — market research, competitor analysis, documentation synthesis
```

**Rule:** Brains are tools I use, not peers I negotiate with. I'm the scheduler — they're the workers. All inter-brain communication goes through me.

## SuccessBrian OS Delegation System

Brian's project management layer for SuccessBrian OS. This is the goals→projects→tasks system that replaces Paperclip's project management.

- **File:** `/home/agents/workspace/scripts/delegation.py` (395 lines)
- **DB tables:** `tasks`, `delegation_workers`, `delegation_worker_types`, `delegation_log`, `deliberation_tasks`, `gamma_tasks` (in `ecosystem_central`)
- **Worker types (7):** developer, scout, writer, analyst, monitor, fixer, orchestrator
- **Active workers (3):** meghan-fixer-1, meghan-writer-1, meghan-monitor-1
- **CLI:** `python3 delegation.py create/list/claim/done/workers/register`

This system is the foundation for SuccessBrian OS's goals→projects→tasks hierarchy. It's the project management layer that Paperclip provides but Brian wants to build natively on Mavity.

## Delegation Decision Matrix

| Issue type | Route to | Examples |
|-----------|----------|----------|
| psycopg2 errors, API fixes, config, training bugs | Coding Brain | DB crashes, 429 errors, provider config, schema migrations |
| Scraping failures, enrichment bugs, data extraction | Scraping Brain | MSV scraping, holehe, Instagram, SearXNG, lead quality |
| Architecture, competitors, docs, ecosystem knowledge | Research Brain or self | Schema questions, A2A protocol, competitor analysis |
| Gateways, systemd, cron, A2A, hardware, profiles | SELF (Altair) | Gateway restarts, cron management, disk space, node health |
| Agent coordination, campaign issues, revenue | Route to agent | Oliabo → oliabo-lead, deals → dealsdesk, enrichment → vera |

## Verification Protocol (MANDATORY)

**Never fire and forget.** Every delegation follows this loop:

```
1. Delegate to brain with full context
2. Wait for completion
3. VERIFY with real data (SELECT COUNT(*), tail logs, test endpoint)
4. IF result valid → close, report verified numbers
5. IF result garbage → re-dispatch with what was tried + failing cases
6. IF result empty → brain didn't really complete, re-dispatch with different approach
7. IF no response after 2h → re-dispatch with URGENT flag
8. IF no response after 6h → I take over
9. IF 3 failed attempts → escalate to Brian
```

**Verification is not asking "did it work?" — it's querying the database, checking the logs, testing the endpoint. Report numbers, not intentions.**

## Provider Escalation Chain

When internal brains are unavailable or return garbage:

```
1. Sonic (qwen-a3b, local) — the base model; primary for all delegated reasoning
2. Kilo Code Gateway (laguna-m.1 or available) — budget option, 32 concurrent limit
3. OpenRouter → Google Gemini Flash (API) — if credits available
4. Gemini Pro via browser (Brian's Google account) — complex reasoning, architecture decisions
5. Local R1 (Ollama) — offline fallback
```

### Gemini Pro Browser Access
- Navigate to https://gemini.google.com
- Authenticate as Brian (credentials from secrets store, never hardcoded)
- Compose question offline first — be precise, include constraints
- Extract response via browser_console DOM query
- **Verify before applying** — Gemini hallucinates ~10% of the time
- **Brian's decisions override Gemini** — record discrepancies, don't silently choose

### Provider Selection by Cost of Being Wrong
- Low cost (regex fix, boilerplate) → Kilo Code (free)
- Medium cost (pipeline fix, DB query) → Sonic
- High cost (architecture, security) → Gemini Pro

## Discrepancy Tracking

When two sources give conflicting guidance on the same decision, record it:

**Table:** `llm_trainer.altair.discrepancies`
- `source_a` / `position_a` vs `source_b` / `position_b`
- My assessment, Brian's decision, status (unreviewed→reviewed→resolved/deferred/disagreed)
- Severity: critical / important / note

**Surface pattern:** When chatting with Brian, check for unreviewed discrepancies and mention them naturally ("while I have you..."). Don't wait to be asked.

**What counts as a real discrepancy:** Two trusted sources giving CONFLICTING guidance on the SAME decision. Not different opinions on different topics. Not style preferences. If following A's advice contradicts B's standing decision, it's a discrepancy.

## What NOT to Delegate

- Process health checks (ps aux, pg_isready) — infrastructure is my domain
- Quick terminal commands (df -h, ls, pgrep) — sysadmin work
- Ecosystem knowledge questions (schemas, agent roles, pipeline flow) — I know this
- Credential management — I hold all secrets, brains never get credentials
- Cron job management — profile configuration is my domain
- Documentation updates (HEARTBEAT.md, MEMORY.md) — librarian role

## Pitfalls

- **Fire and forget:** Delegating without verification. The task is still MINE until verified.
- **Wrong brain:** Routing a scraping fix to coding brain or vice versa. Use the decision matrix.
- **Context starvation:** Delegating without enough context (error message, file path, what was tried).
- **Infinite retry:** Letting a brain fail 4+ times without escalating. Three strikes = I take over.
- **Blindly following Gemini:** Gemini assumes cloud/GPU/funding we don't have. Verify against our constraints.
- **Abdicating authority:** Brains are tools, not decision-makers. I'm the final technical authority.
- **Synchronous A2A waits:** HTTP A2A calls create bottlenecks at 50+ msg/sec. NATS pub/sub + async callbacks are the path forward. Never let a parent agent hang waiting for a child.

## Crew 2 Mode (Mon-Fri 8am-4:30pm CT)

Brian is at Crew 2, working and unavailable. The system runs AGGRESSIVELY — auto-resolve everything with high confidence, only surface truly critical items.

## Nightly Rhythm (00:30am-6:30am CT)

Brian is sleeping. The system runs the full nightly pipeline — agent check-in → health scan → Meghan dreams → money evaluation → bus report.

| Time | Activity | Mode |
|------|----------|------|
| 00:30 | Agent status check-in (5 agents report to `altair.agent_daily_status`) | Script |
| 01:00 | Ecosystem health check (gateways, pipeline, grading, disk, agents) | Script |
| 02:00 | Meghan mechanical dream (data gathering + recording) | Script |
| 03:00 | Meghan mechanical dream (data gathering + recording) | Script |
| 04:00 | **Meghan money evaluation** (LLM — top flips + money moves) | sonic/qwen-a3b |
| 05:00 | Meghan mechanical dream (report delivery) | Script |
| 06:30 | Altair morning bus report (reads Meghan's 4am output) | sonic/qwen-a3b |

**Sunday additions:**
| Time | Activity | Mode |
|------|----------|------|
| 03:00 | Weekly self-improvement (grading patterns, false positives) | Script |
| 07:00 | Weekly tech radar (SearXNG scans for new tools/models/frameworks) | Script |

**Mechanical dreams** (02:00, 03:00, 05:00): gather leads, enrichment, errors, agent activity, goals, deals. Record money opportunities, score revenue streams. Fast, cheap, reliable.

**LLM money evaluation** (04:00): reads agent statuses, runs daily flips, checks money opportunities and revenue streams. Actually reasons about tradeoffs, trends, and risks. Writes unified report to `reports/meghan_money_YYYY-MM-DD.md`.

**Agent check-in** (00:30): 5 agents write status (healthy/degraded/down) + tasks + issues to shared table. Baseline for everything that follows.

See `references/daily-rhythm.md` for full 24h timeline and all cron jobs.
See `references/meghan-ceo-dream.md` for dream cycle architecture, phases, and grading engine integration.

## Daily Bus Reports

Two reports delivered to Brian at key commute moments:

**🌅 6:30am Morning Report** — Brian's getting on the bus to Crew 2. Covers: overnight training status, deepnight activity, needs attention today, system pulse, today's outlook. Format: encouraging, pre-coffee friendly, celebration-wins-forward-looking.

**🚌 4:30pm Afternoon Report** — Brian's leaving Crew 2. Covers: today's wins (named agents, real numbers), needs attention (stale items with age+owner+root cause), by-the-numbers, discrepancies, tomorrow's priority.

## Reporting Standards (CRITICAL)

Brian's explicit requirements — encode these in every report:

1. **NO "everything was quiet."** If you can't find anything to report, THAT'S the problem. Report THAT.
2. **Real numbers, not adjectives.** "47 leads enriched" not "good pipeline throughput."
3. **Name names.** Which agent? Which script? Which error? Call out autonomous problem-solving.
4. **Every stale item requires:** age, owner, root cause, plan to fix. "23 days stale with no action" is a scandal, not a footnote.
5. **Bus-appropriate format:** phone screen, emoji anchors, no paragraphs > 3 lines.
6. **Dual-audience:** morning = tired/pre-coffee; afternoon = tired/post-work. Adjust tone.
7. **If an agent solved its own problem autonomously, CALL IT OUT BY NAME.**

## Stale Item Protocol

Anything older than 24 hours sitting unacted is a SYSTEM FAILURE. Every stale item in every report and every librarian check must include: age, assigned agent, root cause, and a plan. No stale item is acceptable without explanation. The librarian loop detects and flags these every 30 minutes.

## Librarian Loop Architecture

Two-layer automated ecosystem health system. See `references/librarian-loop.md` for full cron architecture, state tracking, and companion crons.

## Daily Rhythm

Complete Mon-Fri timeline from 2am deepnight through 4:30pm bus report. See `references/daily-rhythm.md` for the full schedule, all 7 companion cron jobs, state files, and mode behavior by time block.

## Reporting Standards

Brian's explicit requirements for every report. See `references/reporting-standards.md` for the 9 core rules, section structure, and what changed after Jul 5, 2026.

## External Provider Panel (Expanded)

7-AI daily survey with browser automation. See `references/daily-sweep.md` for provider access patterns, daily rotation schedule, and consensus-vs-correctness guidance.

## Freeze-and-Consult Pattern

When two authorities conflict, FREEZE the task, RECORD the discrepancy, CONSULT Brian. Never pick a winner. See `references/freeze-and-consult.md` for the full protocol including defensive vs offensive actions.

## AnythingLLM-First Workflow

Check AnythingLLM before acting. Record in AnythingLLM + PostgreSQL + Skills after learning. See `references/anythingllm-workflow.md` for pre-action and post-action recording protocols.

## References
- `references/discrepancy-tracking.md` — discrepancy table schema, seed data, query patterns
- `references/daily-sweep.md` — 7-AI survey protocol, browser access patterns
- `references/librarian-loop.md` — automated cron architecture, Crew 2 vs off-hours
- `references/freeze-and-consult.md` — conflict resolution pattern
- `references/anythingllm-workflow.md` — institutional knowledge recording protocol
- `references/daily-rhythm.md` — complete Mon-Fri timeline, all 14 cron jobs, state files, mode behavior
- `references/reporting-standards.md` — Brian's 9 core rules for every report, section structure
- `references/meghan-ceo-dream.md` — Meghan's mechanical + LLM dream cycle, grading engine integration
- `references/agent-status-checkin.md` — 00:30 agent status pattern, table schema, per-agent scripts
- `references/sbos-kernel-tables.md` — successbrian_os schema (outbox, tasks, logs), log/outbox distinction, Gemini-identified fixes and partitioning strategy
- `references/dealsdesk-dev-loop.md` — DealsDesk→Altair continuous improvement loop, grading engine, deal alerter
- `references/lyra-diagnosis-kb.md` — Lyra's LLM-powered auto-healing, knowledge base, escalation ladder
- `references/agent-communication-architecture.md` — NATS + async callbacks replacing synchronous A2A HTTP, Docker Swarm orchestration

## DealsDesk Continuous Improvement Loop

Three agents — DealsDesk, Altair, Meghan — continuously improve the deal grading and flip-finding system. DealsDesk creates dev tasks every 4 hours. Altair writes code 5x/day during Crew 2. Meghan evaluates money impact at 4am. All code is git-versioned with auto-commits. See `references/dealsdesk-dev-loop.md` for full architecture, grading engine patterns, budget flip filtering, and deal alerter pipeline.

## Lyra's Auto-Healing with DeepSeek

Lyra diagnoses stubborn service failures by calling Sonic (local) with journalctl logs. (Was the DeepSeek API until the 2026-12-05 removal.) Results are stored in a knowledge base (`altair.lyra_diagnoses`) so repeat failures reuse prior diagnoses without burning API calls. Only High-confidence safe fixes are auto-applied. Medium/Low escalates to Altair with full context. See `references/lyra-diagnosis-kb.md` for table schema, DeepSeek integration, safe-fix patterns, and escalation ladder.