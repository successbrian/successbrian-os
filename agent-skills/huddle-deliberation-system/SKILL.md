---
name: huddle-deliberation-system
description: "VP huddle: altair + VP, 3 rounds, DB-backed, CEO review. This skill covers the huddle deliberation process between Altair and domain VPs.."
version: 1.0.0
author: Altair
tags: [huddle, deliberation, multi-agent, vp, database]
category: devops
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Huddle Deliberation System

Daily structured deliberation between altair (VP Infrastructure) and domain VPs. Everything written to `ecosystem_central.huddle_*` tables. Meghan reviews as CEO.

## Interactive CLI v3.1 (`huddle`)

The interactive `huddle` command (at `/home/successbrian/.local/bin/huddle`) implements a Rich split-pane layout:

- **Header:** VP Huddle Deliberation | altair ↔ vp-name | Phase + Item + Round
- **Left pane:** Altair (green) — last 8 messages
- **Right pane:** VP agent (red) — last 8 messages
- **Bottom-left:** Brian's Direction (blue) — recent feedback
- **Bottom-right:** Agreements (yellow) — logged agreements

### Flow (v3.1 — Natural Auto-Advance)

1. **Select VP** — number or name from `huddle_vps` table
2. **Agenda Building** — Altair opens with ecosystem context + proposes 2-4 agenda items. VP responds, refines. Final agenda displayed.
3. **Deliberation (3 rounds per item):**
   - Round 1: Altair speaks → VP responds → system waits for Brian
   - Brian types feedback → **auto-advances** to Round 2 (no /next needed)
   - Round 2: Altair speaks (incorporating Brian's feedback) → VP responds
   - Brian types feedback → auto-advances to Round 3
   - Round 3: Altair speaks → VP responds → Brian types feedback → auto-advances to next agenda item
4. **Commands:** `/quit`, `/agree <text>`, `/skip`, `/agenda` only. No `/next`, `/round`, or `/respond` required.

### Critical Design Rules

- **Brian controls the pace.** Agents only speak when rounds advance. Never auto-respond to Brian's input.
- **Split-pane layout is required.** Never degrade to text-only mode. Use Rich `Layout` with `Panel` and `draw()` method.
- **VP domain boundaries.** Each VP stays in their lane. Don't discuss OneTrade in a DealsDesk huddle. Don't discuss DealsDesk pricing in an Oliabo huddle.
- **No phantom deals.** If Brian doesn't know about a deal, it's not real. Don't propagate hallucinated items from previous sessions.
- **Agenda first, then deliberate.** Build an agenda collaboratively before diving into any topic.

### Pitfalls

- **Auto-respond loop:** Never have agents respond to every Brian input. This creates an overwhelming wall of text and makes it feel like the system is speaking FOR Brian. Brian types → system logs and displays → agents speak ONLY when rounds advance.
- **Rich Live display + input() conflict:** Do NOT use `rich.live.Live` display alongside `input()`. They fight for the terminal. Instead, render the layout with `draw()` then use `console.input()` for the prompt.
- **f-string line breaks:** Never split an f-string across multiple lines. Keep f-strings on a single line or use concatenation.
- **Shell bytecode cache:** After updating the huddle script, run `hash -r` or use the full path. Bash caches executable paths.

## Automated Multi-Agent Huddle v2 (Multi-Mode)

Runs autonomously via system crontab — no human types `huddle`. Now supports **4 distinct modes** with different round structures, voting, and agendas. All active VPs role-played via Sonic (local).

## Post-Huddle Learning Protocol (Aug 16, 2026)

**Mandatory after every huddle** — both agents and the ecosystem must learn.

### For Each Participating Agent:
1. **Extract learnings** from `DECISION:` and `TASK:` lines in the session
2. **Update agent's MEMORY.md** — append distilled learnings with date/context. ⚠️ PITFALL (Aug 31 2026): do NOT append via raw file write to `~/.hermes/profiles/<agent>/memories/MEMORY.md` (what `run_huddle.py`'s `update_agent_memory` does). That bloats the canonical memory store (altair's went 2,075→5,695 chars in one cycle, mostly duplicate DECISION/TASK lines) AND trips the `memory` tool's round-trip drift guard (issue #26045), which then REFUSES every subsequent `memory()` write with "Refusing to write MEMORY.md … snapshot saved to MEMORY.md.bak.<ts>". Route learnings through the `memory` tool (dedup, §-delimited) or a SEPARATE per-agent huddle log instead. If already drifted, read the file as bytes, `find('## Huddle Learning')`, truncate at that index (`.rstrip() + '\n'`), write back, retry.
3. **Write to agent_dreams** (altair DB) — overnight synthesis for Meghan's review

### For Ecosystem-Wide Learning:
4. **Broadcast to knowledge_bridge** (altair DB) with `target='all'`:
   - Session ID, agents, focus, key decisions, tasks created
   - Urgency: 'normal' (or 'critical' if blocked)
5. **Scan for cross-VP dependencies** — if decisions/tasks reference another VP's domain, trigger follow-up huddle

### Implementation (run_huddle.py enhancement):
```python
def post_huddle_learning(session_id, left_agent, right_agent, decisions, tasks):
    # 1. Update both agents' MEMORY.md
    for agent in [left_agent, right_agent]:
        append_to_memory(agent, extract_learnings(decisions, tasks))
    
    # 2. Write to agent_dreams
    write_agent_dream(left_agent, session_id, decisions, tasks)
    write_agent_dream(right_agent, session_id, decisions, tasks)
    
    # 3. Broadcast to knowledge_bridge (target='all')
    broadcast_knowledge_bridge(session_id, left_agent, right_agent, decisions, tasks)
    
    # 4. Detect follow-up huddles
    for decision in decisions:
        if references_another_vp(decision):
            trigger_followup_huddle(decision)
```

### Pitfall — Confabulation from SOUL.md
Agents treat SOUL.md as ground truth. **Always verify** claimed capabilities (AnythingLLM workspaces, DB tables, cron jobs) against reality before trusting. The TrafficStreemz agent claimed workspace #15 existed — it didn't.

### Script: `/home/successbrian/scripts/auto_huddle.py`

Pass `--mode` to select: `night-strategic`, `post-shift-exec`, `weekly-council`, `morning-briefing`. Mode auto-detects from current time+day if not specified.

### Four Modes

| Mode | Slots | Rounds | Voting | Purpose |
|------|-------|--------|--------|---------|
| `night-strategic` | Mon/Tue 11:30 PM | 5 rounds | Yes (R4) | Deep-dive strategic planning, multi-topic |
| `post-shift-exec` | Thu/Fri 2:15 AM | 3 rounds | Yes (R2) | Rapid triage after Idemia shift |
| `weekly-council` | Sat 7:30 AM | 6 rounds | Yes (R4) | Full summit: pitches, voting, resource allocation, training gaps. Replaces failed AI Summit |
| `morning-briefing` | Mon/Tue/Thu/Fri 8:30 AM | 2 rounds | No | Overnight digest + today's top 3 priorities |

### Voting Engine

Modes with `include_voting: true` run a voting round:
1. Altair compiles 3-5 ecosystem priorities from all VP responses
2. Each VP casts a vote via Sonic (with reasoning)
3. Altair tallies and declares winner with consensus level
4. Results logged to `huddle_agreements`

### Cron Schedule

```
30 23 * * 1  --mode night-strategic    (Mon night)
30 23 * * 2  --mode night-strategic    (Tue night)
15 2 * * 4   --mode post-shift-exec    (Thu after Wed shift)
15 2 * * 5   --mode post-shift-exec    (Fri after Thu shift)
30 7 * * 6   --mode weekly-council     (Sat summit replacement)
30 8 * * 1   --mode morning-briefing   (Mon morning)
30 8 * * 2   --mode morning-briefing   (Tue morning)
30 8 * * 4   --mode morning-briefing   (Thu morning)
30 8 * * 5   --mode morning-briefing   (Fri morning)
```

No huddles Wed or Sun (Brian's off days).

## Cross-Agent One-on-One Huddles via Hermes Profiles

When the VP has its own Hermes profile (e.g. `trafficstreemz`, `dealsdesk`), a one-on-one huddle is a sequence of `chat -q` calls against that profile. **This mode is stateless by default** — every `-q` invocation starts a fresh session with no memory of previous rounds.

**Critical pitfall:** If you run `trafficstreemz chat -q "status?"` then later `trafficstreemz chat -q "what did we decide?"`, the second query will NOT know what the first one discussed. From the agent's perspective, each `-q` is a brand-new conversation.

**Required pattern — resume the session:**

```bash
# Step 1: start huddle, capture session ID from output
trafficstreemz chat -q "Huddle start: status, what working on, questions?"
# Output includes: Resume this session with: hermes --resume <session_id> -p trafficstreemz

# Step 2: continue same huddle
trafficstreemz chat --resume <session_id> -q "Follow-up: answer to your question 1 is ..."

# Step 3: later, check results
trafficstreemz chat --resume <session_id> -q "Summarize huddle decisions"
```

**Without `--resume`, the huddle never actually accumulates context.** This is the single most common failure mode for cross-agent huddles via CLI.

**Persisting huddle results across sessions:** Because each profile has its own session DB, the resume link only works within that profile's gateway uptime. For durable cross-session huddle records, write agreements/decisions to `ecosystem_central` tables (`huddle_agreements`, `action_items`) inside the prompt so the agent does the DB write itself.

## Programmatic One-on-One Huddles via Hermes Profiles (`run_huddle.py`)

When you need a serious, persisted one-on-one huddle outside the interactive CLI, use `scripts/run_huddle.py`. This is not a replacement for the interactive huddle; it is the automation path for multi-round research, investigation, decisions, tasks, and knowledge sharing between two Hermes profiles.

### When to use

- Cross-profile huddles that must survive beyond a single session
- Huddles that need DB-backed decisions/tasks/knowledge sharing
- Sessions where both agents need SOUL/MEMORY context loaded automatically

### Critical constraint — schema location

- All huddle tables live in database `ecosystem_central`, schema `public`.
- Use `public.huddle_sessions`, `public.huddle_messages`, `public.huddle_agreements`, `public.huddle_tasks`, `public.agent_messages`, `public.huddle_vps`.
- Do not reference `ecosystem_central.<table>` as a schema-qualified name; that path does not exist in this environment.

### Long-prompt CLI workaround

- Passing very long prompts to `hermes chat -q` can fail with `OSError: Argument list too long`.
- `run_huddle.py` now falls back to writing the prompt to `/tmp/huddle_prompt_<agent>_<pid>.txt` when it exceeds safe CLI length, then sends a short file-read instruction instead.
- If you invoke huddles manually, prefer stdin/file-based delivery for long prompts.

### Agent turn behavior

- Each turn runs the target agent’s Hermes profile in a subprocess.
- Expect ~1 message per round per agent, plus optional `DECISION:` / `TASK:` lines.
- After the right agent speaks each round, the runner also writes an `agent_messages` record so the left agent gets a structured update.

## Batch Parallel One-on-One VP Huddles (delegate_task)

Third huddle mode — when Brian says "run one on one huddles with all VPs," use `delegate_task` to fire parallel one-on-one huddles in batches of 3 (max concurrent). Each subagent role-plays both Altair (proposing agenda) and the VP (counter-agenda + deliberation). No interactive CLI, no auto_huddle.py — pure parallel delegation.

1. Query VP_PERSONAS from `/home/successbrian/scripts/auto_huddle.py`
2. Analyze each VP's domain with live data (DB queries, system state)
3. Set Altair's proposed agenda (3 items per VP)
4. Fire in batches of 3 via `delegate_task` — each subagent gets full context, VP persona, agenda, and domain data
5. Results return asynchronously per batch

Full workflow, prompt templates, and VP roster in `references/batch-parallel-vp-huddles.md`.

## Pre-Huddle Infrastructure Assessment

**Mandatory before every huddle.** Run an 8-point infrastructure check on the target VP agent BEFORE building the agenda. The check takes 5-10 minutes and frequently surfaces critical context that changes the huddle's direction — dead gateways, CRITICAL knowledge_bridge messages sitting unread, missing DB tables, stalled prior sessions.

Checklist: (1) Profile existence, (2) Gateway status, (3) Cron jobs, (4) DB tables, (5) A2A registration, (6) Knowledge bridge intel — **pay special attention to any message marked `critical` >4 hours old**, (7) Prior huddles, (8) huddle_vps registry entry.

Full checklist, case study (OneTrade Aug 8, 2026), agent repurposing protocol, and CRITICAL escalation rule in `references/pre-huddle-infrastructure-assessment.md`.

**A2A Pre-Huddle Ping Pattern**: Automated ping + escalation for huddle participants. `pre_huddle_ping.py` runs 30 min before huddle (sends A2A ping to Vera + Lyra via Node Zero hub), `pre_huddle_escalate.py` runs 10 min after (checks Vera inbox; if no reply, escalates to Meghan-alpha). Cron: Tue 20:30 ping, Tue 20:40 escalate. Always use Node Zero hub (100.118.196.66:18087), NOT local hub (127.0.0.1:18087 — lacks agent registrations). See `references/pre-huddle-a2a-ping.md` for full pattern, script templates, and verification checklist.

## Operational State Rule — PostgreSQL-First

**Brian's rule (Aug 8, 2026):** Documentation for code and policies goes in files. All operational state — logs, issues, action items, decisions, event history — goes to PostgreSQL. Never create markdown files for operational data.

| What | Where |
|------|-------|
| Huddle transcripts | `ecosystem_central.public.huddle_*` tables |
| Issue tracking | `ecosystem_central.altair.issues` |
| Action items | `ecosystem_central.altair.action_items` |
| Brian decisions | `ecosystem_central.altair.brian_decisions` |
| Event log (replaces daily .md) | `ecosystem_central.altair.event_log` |
| Code, policies, architecture docs | `/home/altair/config/` (files) |
| Agent-accessible bulletins | AnythingLLM workspace #8 (Agent Ecosystem) |

## Four Circles of Deliberation

The huddle system operates within a larger 4-circle framework:

1. **One-on-One Huddles** (this skill) — Altair ↔ VP, deep-dive, action items
2. **Group Powwows** — auto_huddle.py multi-VP, voting, resource allocation
3. **Brian Briefings** — ONE question at a time via `altair.brian_decisions`, never walls of text. Full rules, format, pitfalls, and SQL patterns in `references/brian-briefing-pattern.md`.
4. **Autonomous Powwow** — Lyra-monitored 2-hour SLA for scrapers/enrichers/crons

Huddles produce issues → issues flow to powwows (if cross-domain) or Brian briefings (if blocked on decisions) → decisions flow back to huddles for execution.

See `/home/altair/config/CONNECTORS.md` for the full cohesive integration architecture.

## Related Skills

- **intelligence-scouting** — Build 24/7 intel databases (crypto, MLM, coin promoters). Use when a huddle identifies a new intelligence domain needing automated scouting.

### Reference Materials
- See `references/pre-huddle-a2a-ping.md` for the A2A pre-huddle ping + escalation pattern (cron Tue 20:30 ping, Tue 20:40 escalation to Meghan-alpha if Vera unresponsive; always Node Zero hub)
- See `references/batch-parallel-vp-huddles.md` for the batch parallel one-on-one VP huddle pattern via delegate_task — full workflow, prompt templates, VP roster, and Aug 8, 2026 example session.
- See `references/pre-huddle-infrastructure-assessment.md` for the mandatory pre-huddle infrastructure checklist, agent repurposing protocol when an agent's own research invalidates its mission, and the CRITICAL knowledge_bridge → huddle escalation rule (any message marked `critical` >4 hours old must trigger an immediate huddle).
- See `references/vera-huddle-case-study.md` for reusable diagnostic patterns from the Aug 8, 2026 Vera huddle: MSV dead-scraper detection (0 rows vs 12+ processes), gateway `active_agents:0` vs independent workers, enrichment success-rate calculation methodology, and PG timeout avoidance on large tables.
- See `references/data-verification-pattern.md` for the Aug 8, 2026 lesson on trusting raw events over aggregated metrics — query both tables, check entity_id patterns for test/synthetic markers before reporting revenue/profit numbers to Brian.
- See `references/scraper-audit-methodology.md` for Lyra's proven 5-section pattern for auditing any scraper fleet: process inventory, spawn sources, DB table verification, root cause of undetected failure, and permanent monitoring architecture. Proven on 19-process MSV fleet (Aug 8, 2026).
- See `references/altair-dealsdesk-huddle-schema.md` for the actual database schema and sample data from the August 7, 2026 altair vs dealsdesk huddle session.
- See `references/brian-workflow-implementation.md` for detailed implementation of Brian's requested workflow and Rich Layout split-pane features.
- See `references/datetime-fstring-fix.md` for fixes to datetime handling and f-string syntax errors encountered during the August 7, 2026 session.
- See `references/saturday-summit-phase1-synthesis.md` for the Phase 1 Synthesis workflow that runs BEFORE the weekly-council auto-huddle: querying round1_responses, classifying agents, running Hot Seats, and writing state files to summit.session_log.
- See `references/saturday-summit-phase2-strategy.md` for the Phase 2 Strategy workflow (9:30-11:00am): finding contradictions, silent gaps, and opportunity pitches from Phase 1 data. Writes to summit.session_log (round=3) and summit.opportunity_pitches. Verdicts: greenlit/redirected/spiked.
- See `references/saturday-summit-phase3-commitments.md` for the Phase 3 Commitments & Output workflow (11:00am-1:30pm): extracting 44 agent commitments, detecting dependency conflicts, scoring training gaps, creating dev tasks in llm_trainer, and producing 3 deliverables (DB summary, filesystem record, 3-tap Telegram digest). Writes to summit.commitments, summit.training_gaps, summit.session_log, and altair.dev_tasks.
- See `references/subprocess-cli-provider-failure-aug26.md` for the Aug 26 2026 diagnosis of why `subprocess.run(['hermes', ...])` CLI invocations hang on provider 402 or return "No LLM provider configured", and why `delegate_task` in the main session is the only working fallback.

## Pitfalls

- **Operational state in files:** NEVER write issue logs, event logs, or decision tracking to markdown files. Use PostgreSQL tables in `altair.*` schema. Brian explicitly corrected this Aug 8, 2026.
- **Stale `active` sessions never close on crash/hang:** if a huddle process dies mid-run, its `public.huddle_sessions` row stays `status='active'` with `ended_at=NULL` forever. Audit found 5 orphans on Aug 19 2026 (altair↔trafficstreemz from Aug 15, and 4× enrichment-specialist↔* from Aug 9). Cadence counting is unaffected (it only counts `completed`), but the "current huddles" view gets polluted. Reap stale actives (mark `active`→`abandoned` where `started_at < NOW() - INTERVAL '1 hour'` and no recent `huddle_messages`) or flag them during any audit.
- **Shell bytecode cache:** After updating `~/.local/bin/huddle`, run `hash -r && rm -rf ~/.local/bin/__pycache__/`. Bash caches executable paths; Python caches compiled bytecode. Both must be cleared or the old code runs.
- **Nemotron timeout:** DealsDesk uses Nemotron 120b which can take 300s. Timeout set to 300s.
- **Topic extraction is regex-based:** Agents MUST use format `TOPIC: name — summary`. Loose formatting causes fallback to "General Review."
- **Rich Layout is not interactive:** The split-pane renders as terminal text, not widgets. All data is in the DB for querying.
- **Display Variability:** Depending on terminal environment and timing, the Rich Layout split-pane may not always be visible after agent selection. The system provides a functional text-based interface that maintains all huddle functionality including messaging, command processing, and database logging. All core features remain operational regardless of display mode.
- **Do NOT wrap deliberation loop in try/except:** Indentation is fragile. DB writes are the safety net.
- **Only VP-level agents:** Sub-agents and infrastructure are excluded. Meghan is CEO — never in huddles.
- **CRITICAL knowledge_bridge → huddle escalation:** Any knowledge_bridge message with `urgency = 'critical'` that is >4 hours old and unacknowledged MUST trigger an immediate huddle. The OneTrade agent filed three CRITICAL exit-scam reports (IDs 4136, 4204, 4223) that sat unread for days with no huddle. Never let critical intel go stale. Altair should poll knowledge_bridge for critical messages every 30 minutes.
- **PG timeouts on large tables during pre-huddle assessment:** Step 4 of the pre-huddle check (DB tables) can timeout on large PostgreSQL tables like `people.people` (5.6M+ rows). Use `COUNT(*) ... LIMIT 1` or query `pg_stat_user_tables.n_live_tup` for row estimates instead. The Vera huddle (Aug 8, 2026) hit a 10s timeout on `SELECT COUNT(*) FROM people.people WHERE msv_date IS NULL`. Prefer `n_live_tup` estimates and `LIMIT` clauses — never `SELECT COUNT(*)` without a WHERE filter on indexed columns.
- **SQL syntax errors in multi-line strings:** When encountering `SyntaxError: unexpected character after line continuation character`, check multi-line strings (especially SQL statements in the `init_database()` function) for `\\\\\\\\\\\\\\\\n` characters in the middle of statements. Line continuation characters should only appear at the end of lines in Python source code, not within string contents. This commonly occurs in malformed SQL `CREATE TABLE` statements where column definitions are incorrectly broken across lines. [FIXED in huddle script v2.0.0 - see references/sql-syntax-error-fix.md]
- **Parameterized queries for multi-line content:** When logging agent messages containing quotes, multi-line text, or user-generated content, ALWAYS use parameterized queries (`c.execute(\"INSERT INTO table (columns) VALUES (?, ?, ?)\", (val1, val2, val3))`) rather than string formatting. String formatting with multi-line content containing quotes can cause `unterminated string literal` or `syntax error` exceptions. This was learned during the altair vs dealsdesk huddle session (Aug 7, 2026) when logging detailed responses.
- **F-string and datetime handling:** When displaying datetime objects from sqlite3, always check if the value is a string or datetime object. Use `hasattr(created, "strftime")` to differentiate. Also, be cautious with f-strings that span multiple lines; ensure the f-string is properly terminated on a single line to avoid `unterminated f-string literal` errors. This was fixed in the huddle script after encountering a syntax error during session history display on August 7, 2026.
- **Subprocess CLI to hermes fails when provider is exhausted (402):** When invoking Hermes agents via `subprocess.run(['hermes', ...])` — as `run_all_deliberation.py` and `run_huddle.py` do — an exhausted primary provider (e.g. DeepSeek 402) causes the subprocess to **hang in a retry loop** (TimeoutExpired after 30–45s, no output). Switching to a different provider in subprocess context returns `"No LLM provider configured"` because the CLI subprocess cannot load provider config or `hermes_tools`. The `delegate_task` path in the **main session** is the only working fallback — it runs in-process with full access to the provider fallback chain (DeepSeek → KiloCode → Nemotron → Gemini/OpenRouter), skills, DBs, and hardware state. See `references/subprocess-cli-provider-failure-aug26.md`.
- **auto_huddle.py hardcoded LLM fallback chain can fail fleet-wide (Sep 1, 2026):** `scripts/auto_huddle.py` uses a hardcoded `call_deepseek()` → `call_kilocode()` fallback. When DeepSeek is 402 (low balance) AND Kilocode's hardcoded URL has a typo (`ai.kilocode.ai` → NXDOMAIN, `api.kilocode.ai` → 404), every VP response returns the error string instead of actual deliberation. Fix applied: patched fallback to local Ollama (`localhost:11434/api/chat`, model `qwen2.5:7b`). **Caveat:** local Ollama is too slow for 9-VP deliberation — ~6s per call × 30 calls = script timeout at 600s. For production huddles, the real fix is to delegate to Hermes `delegate_task` (in-process, full fallback chain) instead of hardcoding external URLs in the script. See `references/auto-huddle-llm-fallback-recovery.md` for the full diagnosis and manual recovery pattern.
- **Stale `active` sessions never close on crash/hang:** if a huddle process dies mid-run, its `public.huddle_sessions` row stays `status='active'` with `ended_at=NULL` forever. Audit found 5 orphans on Aug 19 2026 (altair↔trafficstreemz from Aug 15, and 4× enrichment-specialist↔* from Aug 9). Cadence counting is unaffected (it only counts `completed`), but the "current huddles" view gets polluted. Reap stale actives (mark `active`→`abandoned` where `started_at < NOW() - INTERVAL '1 hour'` and no recent `huddle_messages`) or flag them during any audit.
- **Model slow-on-large-prompt ≠ provider down — switch the MODEL (`-m`), not the provider (Aug 31 2026).** `run_huddle.py`'s `run_agent_turn` hardcodes `--provider kilocode -m kilo-auto/free`. After a kilocode config resync flipped the free-tier `fallback_model` to a 550B "ultra" model, `kilo-auto/free` hung >120s on altair's ~8.4KB context (SOUL.md+MEMORY.md) while 5KB prompts took ~10s and short prompts ~7s → every huddle timed out all turns into empty no-ops. FIX: patch `run_huddle.py` to `-m stepfun/step-3.7-flash:free` (SAME `--provider kilocode`) — ~31s/turn with real TASK:/DECISION: output, NO `delegate_task` needed. So `delegate_task` is NOT the *only* fallback; a model swap is often faster. DIAGNOSTIC LADDER to isolate provider-alive-but-slow: (a) `hermes chat -q "Reply OK"` (~7s ⇒ provider alive); (b) time the exact agent context (`SOUL.md + memories/MEMORY.md`) under `timeout 120`; (c) a huddle subprocess showing ~4s CPU over 140s wall is blocked on network I/O, not compute. Root-cause check: `/home/agents/workspace/config/kilocode-gateway.json` → `fallback_model` (a 550B "ultra" model will hang on anything non-trivial).
- **Aggregated metrics lie — verify against raw events:** Never report revenue/profit/cost numbers from aggregated tables (`velocity_metrics`, summary views) without cross-checking against raw source events (`velocity_events`). The Aug 8, 2026 Monetization Specialist huddle reported DealsDesk at -$125 loss based on `velocity_metrics.total_profit_usd`. Raw `velocity_events` revealed all entity IDs were `TEST-MKT-*` — synthetic test data, not real flips. Brian caught it immediately. Pattern: query both the metric table AND the raw event table. Check entity_id patterns for `TEST-`, `MOCK-`, `DEV-`, `SYNTH-` prefixes. If metric says a number, find the raw events that produced it. See `references/data-verification-pattern.md`.
- **Explain jargon on first use — Brian doesn't live in the codebase:** Define every acronym and system name the FIRST time it appears in a huddle or briefing. DIDS, MSV, SBOS, A2A — spell it out, say what it does in one sentence, then use the acronym. Brian corrected this Aug 8: "I do not know what DIDs is." If Brian has to ask what something means, the explanation came too late.
- **Detection gap is as important as root cause:** When something has been broken for days (cron ticker: 6 days, MSV scrapers: unknown, Gamma: 34 days), don't just report WHAT broke. Report WHY it wasn't detected. Trace the monitoring gap: watchdog absent? Alerting misconfigured? Process alive but output dead? The Aug 8 cron ticker freeze went 6 days because Lyra had no systemd service, the external watchdog was never installed, and the health check measured "process alive" not "jobs succeeding."

## UI: Rich Layout over Textual

Use `rich.Layout` for split-pane display, NOT Textual. Textual's async model conflicts with blocking `subprocess.run()` agent calls. Rich Layout renders static terminal output that scrolls naturally.

Model names are shortened for display: `deepseek/deepseek-v4-pro` → `deepseek v4 pro`, `kilocode/nvidia/nemotron-3-super-120b-a12b:free` → `nemotron 120b`.