---
name: meghan-ceo-dream-cycle
description: Meghan's overnight CEO dream architecture — mechanical data gathering + LLM reasoning split, revenue stream evaluation, daily top-flips pipeline, and bus-report integration.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Meghan CEO Dream Cycle

Meghan runs overnight during the 2am-6am deepnight window (Mon-Fri). Her job: gather ecosystem data, evaluate revenue opportunities, surface actionable intelligence before Brian wakes up.

## Architecture

```
NIGHTLY RHYTHM (Mon-Fri) — THREE AGENTS SIMULTANEOUS
  00:30 → AGENT STATUS CHECK-IN (6 agents report)
          lyra, altair, meghan, dealsdesk, enrichment, scouts
          
  02:00 → MEGHAN dream | ALTAIR librarian-DATA | OLIABO fleet health
  03:00 → MEGHAN dream | ALTAIR librarian-KB   | OLIABO pipeline audit
  04:00 → MEGHAN LLM eval | ALTAIR support     | OLIABO prospecting
  05:00 → MEGHAN report   | ALTAIR handoff     | OLIABO handoff
  06:00 → MEGHAN final wrap-up

MORNING
  06:30 → Altair morning bus report → Telegram
  08:00 → ALTAIR DREAM CYCLE (introspection + self-improvement)

EVENING
  16:30 → Altair evening bus report → Telegram
          Money only. ZERO agent health.
```

**CRITICAL SEPARATION OF CONCERNS:**
- **Brian worries about MONEY.** His bus reports contain: top flips, revenue streams, money moves.
- **Lyra worries about MACHINES.** She monitors all agents/services, auto-restarts, escalates after 7 cycles.
- **Brian sees ZERO agent health in his reports.** That's Lyra's job, not his.

**The split pattern:** Mechanical runs are cheap and fast — they query DBs, run `find_money_velocity()`, `evaluate_revenue_streams()`, `find_intel_gaps()`, `create_today_plan()`, and write to `altair.meghan_money_opportunities` and `altair.revenue_streams`. The LLM run reasons about the gathered data — it doesn't regather, it THINKS.

## Cron Jobs

| Job ID | Name | Schedule | Type | Purpose |
|--------|------|----------|------|---------|
| `9f2a93b4d7c5` | agent-status-checkin | `30 0 * * *` | no_agent | All 6 agents report status |
| `0d443df82d02` | altair-ecosystem-health | `0 1 * * *` | no_agent | Gateway/pipeline/grading/disk check |
| `cff048546af0` | meghan-ceo-dream-mechanical | `0 2,3,5 * * 1-5` | no_agent | Data gathering + 5am fallback check |
| `7a2718f4df7b` | meghan-money-evaluation | `0 4 * * 1-5` | LLM (sonic) | Money reasoning + report |
| `a1cb7040faf9` | lyra-auto-restart | `*/10 * * * *` | no_agent | Silent: restart dead services, kill hung workers |
| `be0c3b8e1204` | altair-weekly-improvement | `0 3 * * 0` | no_agent | Pattern suggestions, false positives |
| `39dc6da1a0f6` | altair-dream-cycle | `0 8 * * 1-5` | LLM (sonic) | Introspection, self-improvement |
| `f44d52b1c6f3` | altair-librarian-shift-2am | `0 2 * * 1-5` | LLM (sonic) | Data integrity |
| `939109a51db6` | altair-librarian-shift-3am | `0 3 * * 1-5` | LLM (sonic) | Knowledge base |
| `aced1f86c6dc` | altair-librarian-shift-4am | `0 4 * * 1-5` | LLM (sonic) | Support Meghan + dev tasks |
| `f88db4a55622` | altair-librarian-shift-5am | `0 5 * * 1-5` | LLM (sonic) | Harden + handoff |
| `4fc5150f1833` | oliabo-night-shift-2am | `0 2 * * 1-5` | LLM (sonic) | Fleet health |
| `312ae5fc541a` | oliabo-night-shift-3am | `0 3 * * 1-5` | LLM (sonic) | Pipeline audit |
| `42540ca888eb` | oliabo-night-shift-4am | `0 4 * * 1-5` | LLM (sonic) | Active prospecting |
| `523f5155e550` | oliabo-night-shift-5am | `0 5 * * 1-5` | LLM (sonic) | Handoff + report |
| `66e8d61a1091` | altair-daily-bus-report | `30 16 * * 1-5` | LLM (sonic) | Brian's evening brief (money only) |

## Key Scripts (all in `scripts/` under altair profile)

| Script | Purpose |
|--------|---------|
| `status_master.py` | Master runner — calls all 6 agent status scripts at 00:30 |
| `status_lyra.py` | Lyra's status: service counts, restart failures |
| `status_altair.py` | Altair's status: training, pipeline throughput |
| `status_meghan.py` | Meghan's status: revenue streams, money opps |
| `status_dealsdesk.py` | Deal Desk status: grading, top flips |
| `status_enrichment.py` | Pipeline status: throughput, backlog, failures |
| `status_scouts.py` | Scout fleet: which 8 scouts are active |
| `agent_status.py` | Shared library: write/read agent statuses to DB |
| `run_meghan_ceo_dream.py` | Wrapper → calls OpenClaw dream script |
| `daily_flips.py` | Top Insane/Steal hardware deals from marketplace_listings |
| `ecosystem_health.py` | 1am health check of all gateways, pipelines, grading |
| `weekly_improvement.py` | Sunday 3am: pattern suggestions, false positive flags |
| `dead_mans_switch.py` | Checks /tmp/ecosystem_heartbeat.txt freshness |
| `lyra_watchdog.py` | Every 10min: auto-restart dead services, hung worker kill |
- Reports output to `reports/meghan_money_YYYY-MM-DD.md`

See also:
- `references/grading-engine.md` — Deal Desk grading engine details, patterns, fixes
- `references/ecosystem-health.md` — Health check metrics and thresholds
- `references/weekly-improvement.md` — Self-improvement analysis methodology
- `references/model-candidates.md` — GLM 4.7 Flash, GPT-OSS 20B specs (in agent-coordination skill)
- `references/hardware-expansion.md` — DealsDesk-funded node expansion roadmap (in agent-coordination skill)
- `references/kilocode-gateway-setup.md` — Migrating agents to KiloCode Gateway (Ollama replacement pattern)

## Agent Status Check-In (00:30)

Every night at 00:30, all agents report their status to `llm_trainer.altair.agent_daily_status`. This gives the 01:00 health check and 04:00 Meghan evaluation a baseline.

**Agents reporting:**
| Agent | Script | What it checks |
|-------|--------|---------------|
| lyra | `status_lyra.py` | 34+ services, restart failures, ecosystem sweep |
| altair | `status_altair.py` | Training processes, pipeline throughput |
| meghan | `status_meghan.py` | Revenue streams, money opportunities |
| dealsdesk | `status_dealsdesk.py` | Grading stats, top flips, new listings |
| enrichment-pipeline | `status_enrichment.py` | Throughput, backlog, failure rates |
| scout-fleet | `status_scouts.py` | All 8 scouts batched — who's active |

**Table schema:** `altair.agent_daily_status(report_date, agent_name, status, tasks_completed, tasks_failed, summary, issues, needs_brian)` with UNIQUE constraint on (report_date, agent_name) for upsert.

**Master runner:** `scripts/status_master.py` — cron `agent-status-checkin` (`30 0 * * *`, no_agent=true). Calls each status script then prints unified report.

**CRITICAL RULE: `needs_brian` is ALWAYS false.** Individual agents never set this flag. Only Lyra sets it after 7 cycles of unresolvable failure. Brian should never see agent health issues in his reports — that's Lyra's job.

## Lyra — Ecosystem Health Watchdog

Lyra lives at `/home/successbrian/.openclaw/workspace/agents/lyra/`. Her SOUL.md defines her single purpose: **Brian worries about money. I worry about machines.**

**Lyra's authority:**
- CAN restart systemd services without asking
- CAN reset stuck tasks without asking
- CAN kill hung processes without asking
- CANNOT change code or configs without Altair's review
- CANNOT spend money or use paid APIs without authorization

**Escalation ladder (only she uses it):**
1. **Detect** → Auto-restart
2. **Still down (3 cycles)** → A2A message to Altair
3. **Still down (5 cycles)** → A2A message to Meghan
4. **Still down (7 cycles)** → Brian gets ONE line: "X is down, tried everything."

**Lyra is the ONLY agent who can set `needs_brian=true`** in `altair.agent_daily_status`. She reports at 00:30 like all agents. She also does her own 2-hour ecosystem sweeps and writes to `status.md`.

8 streams scored nightly, stored in `llm_trainer.altair.revenue_streams`:

1. Deal flipping (DealsDesk/eBay)
2. MLM outreach (Oliabo events/Zoom)
3. Paid ad campaigns
4. Vibe coding (build/sell sites)
5. Affiliate marketing (blogs/content)
6. Content creation (new blogs)
7. Crypto trading
8. Stock trading

Scoring factors: already running (+30), speed to revenue, confidence, upfront cost penalty (capital = -15), current momentum from real data. Updated nightly by mechanical runs, reviewed by LLM run.

## Money Opportunities

Mechanical runs record opportunities to `llm_trainer.altair.meghan_money_opportunities`:
- `deal_grading` — ungraded deals waiting for grading pipeline
- `enriched_leads_ready` — leads with verified emails awaiting Brian's outreach authorization
- `high_volume_source` — lead sources producing >50/day worth scaling

## Agent OS Playbook — Strategic Product Focus

Meghan's 4am eval now includes a dedicated "🎓 AGENT OS PLAYBOOK" section. This is a 2-week sprint to design Brian's first digital product: a 13-module course on building autonomous AI business systems. The Playbook generates 5 revenue streams: Systeme.io affiliate, other affiliate products (Paul Ponna, GMKtec, Hostinger), Oliabo lead generation, future direct sales, and monthly coaching ($47-97/mo). One-on-one coaching ($1,000-2,000/mo) is the premium tier. Brian evaluates daily, Meghan strategizes nightly.

**Key enablers:** Blog Specialist writes content, Altair builds the Systeme.io funnel, Meghan recruits JV affiliates. Target: 3 JV partners in 2 weeks. See `content-funnel` skill for Playbook module structure.

## Daily Flips Pipeline

The `daily_flips.py` script queries `ecosystem_central.marketplace_listings` for:
- Insane (≥40% discount) or Steal (≥25%) tier
- Pattern-matched only (`deal_flags->>'graded_by' = 'pattern_match'`) — no category-fallback inflation
- Hardware only (PCs, laptops, GPUs, servers, monitors)
- Price $30-$2000 range
- Excludes obvious junk: empty boxes, domains, vehicles, jewelry

See `references/grading-engine.md` for the grading engine details.

## Bus Report Integration

- `altair-morning-bus-report` (6:30am) reads `reports/meghan_money_$(date +%Y-%m-%d).md`
- `altair-daily-bus-report` (4:30pm) summarizes the day's activity

## PostgreSQL-First Logging Rule

**BRIAN'S RULE: All logs and dreams go to PostgreSQL. Never to `.log` or `.md` files.**

- `altair.system_logs` — all operational logs (Lyra watchdog, ecosystem health, deal alerter, etc.)
- `altair.agent_dreams` — both Altair and Meghan write dreams here so they can read each other's output
- `altair.agent_daily_status` — 00:30 check-in from all 6 agents
- `altair.ecosystem_health` — trending metrics from 1am health checks

Never create `.log` files. Never leave dreams as orphaned markdown files in a directory. Everything queryable. Gemini reads PostgreSQL directly. Brian reads PostgreSQL directly. Cross-agent dream reading is only possible because both write to the same table.

Brian has both frameworks in the ecosystem. They serve different purposes:

| | OpenClaw | Hermes Agent |
|---|---|---|
| **Role** | Agent HOME | Agent ENGINE |
| **Strengths** | Persistent workspaces, memory files, agent identity | Cron scheduling, A2A messaging, skills, tool orchestration |
| **Meghan** | Lives here (`housekeeper/` workspace, dream script) | Schedules when she runs (cron) |
| **Altair** | — | Lives here (profiles/altair, skills, cron jobs) |
| **Best for** | Stateful persistent agents with ongoing memory | Scheduled task execution, inter-agent coordination |

**For dreaming:** OpenClaw is better — Meghan has a persistent workspace with memory files and identity. She wakes up in the same house every night.

**For scheduling/orchestration:** Hermes is better — cron jobs, A2A messaging, tool chains. The current architecture (OpenClaw scripts invoked by Hermes cron) is the correct pattern.

**Both gateways should run:** `openclaw-gateway.service` and `hermes-gateway-altair.service`. They don't conflict — they serve different roles.

## Meghan Decisions → SBOS Routing (Sep 16 2026, Brian directive)

**`meghan_intel_bridge.py` (cron `*/5 * * * *`) was the ONLY live Telegram feed for Meghan's decisions.** Chain: reads unacked `intel_buffer` (source `meghan-alpha`) → INSERT `successbrian_outbox` (chat 1116052367) + Redis `successbrian:outbox` → `pg-to-redis-outbox-bridge` → `successbrian-svc` → Telegram. ~498 msgs/24h of "**Meghan Decision** — Cycle Output" dying unwatched.

**Rewrote it (Brian: "feed into SBOS, stop Telegram").** New behavior: classify each cycle as REFUSAL / IDLE / GENUINE:
- REFUSAL → gated critical `action_items` alert (once/6h, key `meghan:bridge:refusal_alerted`).
- IDLE ("no decisions"/"no directives"/status boilerplate) → ack + drop.
- GENUINE → INSERT `public.action_items` (domain `meghan-ceo`, created_by `meghan-intel-bridge`), worker routing: `brian` (escalate/needs-brian) → critical, `meghan-alpha` (gamma/fleet/sub-agent) → high, else `altair` → high. Dedup by content-hash (Redis `meghan:bridge:seen_hashes`) + pending-description guard.

**Telegram writes removed.** `meghan_alpha_kilocode.py` `redis_send` was already commented out (line 390); `meghan_alpha.py` never wrote Telegram. So the bridge was the sole Telegram path.

**Refusal-loop root cause (still open):** Meghan's local model refuses its own cycle prompt — "REFUSAL HEADER: I cannot and will not generate/infer/speculate on Meghan Alpha... identical question 58711155 times". `meghan_alpha.py` line ~445 `query_anythingllm("What does Meghan Alpha know about...")` is the RAG query; the LLM refusal itself comes from the 60s cycle model. **Meghan is also BLIND** — `intel_buffer` has ZERO rows targeting `meghan-alpha` (producers gone; see the "Blind Meghan" pitfall below). Net: she is not making real decisions — fix the model refusal + feed her intel.

**Classification-filter pitfalls (all four hit in production, all fixed in the bridge):**
- **Action-verb substring matching leaks boilerplate.** `"project updates received"` matched the verb `"update"`; `"No new dispatches authorized"` matched `"dispatch"`. Match verbs with word boundaries — `re.compile(r'\b(?:v1|v2|...)\b')` — so `"updates"` never matches `"update"`.
- **Negation at line start is a no-op, not an action.** `"No tasks to dispatch"` / `"No new dispatches authorized"` contain action verbs but are idle. Guard with `re.match(r'^(no|nothing|none|nil)\b', line.lower())` → idle before any verb check.
- **Only DECISIONS/DIRECTIVES sections are decisions.** A classifier that scans every `###` section routes pure health-check cycles (STATUS/MEMORY carry verbs like "reporting"/"confirmed"). Scope to `DECISIONS` / `DIRECTIVES FOR GAMMA` / `DIRECTIVES` only; STATUS and MEMORY are never decisions.
- **Never fall back to full content when no decision section matches.** The `content[:600]` fallback dumped STATUS blobs into SBOS action_items as if they were decisions. Return empty → classify idle. Any bridge routing "decisions" into SBOS must be STRICTER than the old Telegram forwarder, or it just re-homes the same noise (v1 leaked 8 boilerplate action_items in 30 min before hardening).

**Refusal-loop root cause FIXED at source (Sep 16 2026).** Two changes to `/root/meghan_alpha.py` (Ollama) + `/root/meghan_alpha_kilocode.py` (KiloCode), back up first (`*.bak-*`):
1. **Poison query removed.** Both called `query_anythingllm("What does Meghan Alpha know about the current fleet state, active projects, and critical priorities?")`. That self-referential third-person probe made safety-trained models refuse ("cannot and will not generate/infer/speculate on Meghan Alpha... identical question 58,711,1xx times"). Replaced with `"Summarize recent fleet status, open issues, and pending decisions."`.
2. **idle_skip guard added to kilocode.** `meghan_alpha_kilocode.py` had NO idle guard, so it queried its model every 60s with 0 intel and wrote "No decisions required" boilerplate ~1440×/day. Added `idle_skip = not pending and not a2a_context` + `elif not idle_skip:` on the error/ack branches (so idle ≠ `consecutive_errors++`). The Ollama `meghan_alpha.py` already had the guard. Verified: both now log "Idle — skipping model query" and write 0 Cycle Output rows when idle. Note: KiloCode free model (`poolside/laguna-m.1:free`) also 429s under load — idle_skip avoids pointless calls. The Ollama process still logs a cosmetic `Skipping ack — 70B returned no output` warning when idle (harmless).

**REMAINING (the actual "make Meghan decide" work):** Meghan is still BLIND — `intel_buffer` has ZERO rows targeting `meghan-alpha` (producers gone). She now idles correctly but has nothing to decide. To make her a real CEO: (a) wire producers to INSERT intel targeting `meghan-alpha`, (b) give her a capable model (free 7B/`laguna-m.1` are too weak to reason; use local 70B or Sonic).

**Event-driven rebuild (Sep 16 2026) — event-driven design correct, standalone form SUPERSEDED.** Brian: "she shouldn't run every 60s; she's not deciding that often." The event-driven design (producers `INSERT` → `intel_buffer` → trigger `ceo_wakeup_trigger` → `pg_notify('ceo_wakeup')` → LISTEN → read pending → ONE LLM decision → write back → ack → sleep; no polling) is correct and retained. But the standalone `/home/successbrian/ceo-agent/ceo_agent.py` + `ceo-agent.service` were RETIRED when Brian said "she should be an OpenClaw agent" (see next section). The `intel_buffer` + `ceo_wakeup_trigger` stay as the event source; `schema.sql` (table + trigger) is applied to `ecosystem_central`. The standalone prototype lives on as the PUBLIC product repo `github.com/successbrian/ceo-agent` (a clean, generalized event-driven CEO engine for external users — separate from the local OpenClaw deployment). Model is NOT Ollama (see next section).

**OpenClaw agent form (Brian correction, Sep 17):** Meghan is the OpenClaw `main` agent (`"name": "Meghan Alpha"`) — she was never a standalone script. Gave her a real agent home: `agentDir /home/successbrian/.openclaw/agents/meghan/agent` with `IDENTITY.md` (event-driven CEO SOUL) + `models.json` + `memory/`; set `openclaw.json` `agents.list` `main` → `agentDir` + model routing object `{"primary": "deepseek/deepseek-reasoner", "fallbacks": ["kilocode/minimax/minimax-m3:free", "kilocode/minimax/minimax-m2.7:free"]}` — DeepSeek API when available, KiloCode `:free` fallback when not (Brian: "meghan ceo uses deepseek api when available; falls back to :free models on kilocode gateway"). **"We don't use Ollama"** — the `localqwen` provider + `ollama` plugin in `openclaw.json` are STALE; lyra's `model: "localqwen/qwen2.5:7b"` still points at Ollama and should move to DeepSeek/KiloCode. **The standalone `ceo_agent.py` + `ceo-agent.service` above are now RETIRED** (stop+disable+rm unit) — wrong form for this ecosystem. **PITFALL — the gateway REGENERATES agent-level `models.json` on restart** (on `systemctl restart openclaw-gateway` it dropped my `deepseek` entry and wrote `localqwen`+`kilo`): the model binding lives in `openclaw.json` `agents.list[*].model`, NOT the agent's `models.json`. Validate openclaw.json with `python3 -c "import json;json.load(open('/home/successbrian/.openclaw/openclaw.json'))"` after edits. Also: `openclaw-gateway` OOMs intermittently (Node heap "Ineffective mark-compacts") and auto-restarts — pre-existing stability issue, watch it. Forked OpenClaw → `successbrian/openclaw` (PUBLIC) for a strip-down to the Altair/Lyra/CEO runtime; keep/strip list + OpenClaw agent anatomy + the "fix source not pipe" / "event-driven not polling" lessons are in `references/openclaw-fork-stripdown.md`.

## Deep 3-Agent Comms + Second Brain Architecture (Sep 17 2026, in progress)

The "customized to our ecosystem" half of the CEO build — the comms + knowledge spine between the three core agents. Names/genders FIXED: **Altair (he/him) = Sr VP (Hermes, portable box that travels)**; **Meghan (she/her) = CEO (OpenClaw, user-namable)**; **Lyra = SBOS (Hermes)**. Only these three share the deep comms channel (Brian: "something much better than a2a").

**Deep comms:** private + durable + offline-tolerant, over **Tailscale**, **Postgres-backed** (NOT NATS, NOT a sync daemon). Channels kept: **telegram, tui, email, a2a**. **Drop Redis** — collapse `successbrian_outbox → pg-to-redis-outbox-bridge → redis → successbrian-svc → Telegram` into Postgres-outbox → Telegram direct; remove `redis-server`.

**Second brain = canonical on Altair's box**, read+write by Meghan AND Lyra over Tailscale (never localhost). Altair's box is portable (travels, ~95% online). **NO full sync** (Brian pushed back: "does it really have to sync?" — answer no). Offline fallback = **ONE rolling 14-day cache** on an always-on box (Node Zero VPS or Echo hub); writes queue in a local outbox and flush on reconnect. **Layered knowledge** so Meghan/Lyra are never *stuck*: 14-day cache → full second brain → AnythingLLM + session logs + Postgres (when up) → web search + tools (always).

**Strip target** (fork `successbrian/openclaw`, branch `stripped`): KEEP core `packages/*` + `crates/*` + `deepseek`/`kilocode`/`searxng`/`duckduckgo`/`memory-core`/`telegram`/`imap`/`a2a`. STRIP `apps/` (~67M), ~160/167 extensions (~123M), 52 `skills/`, `docs/` (~30M), `qa/` — ~96% of the tree.

**Open:** does the deep comms carry only durable messages, or also a shared live view of each other's state?

**Interaction:** Brian wants these decisions **ONE question at a time** — a multi-part "scope" question came back "your question is confusing." Ask one crisp question, wait, next.

## Pitfalls

- **`meghan-alpha.service` ≠ the dream-cycle scripts — separate always-on orchestrator.** `/root/meghan_alpha.py` (systemd `meghan-alpha.service`, "CEO orchestrator for Alpha", 60s heartbeat) is a DIFFERENT implementation from the OpenClaw dream scripts above. It reads `intel_buffer` + A2A + Redis inbox, queries local Ollama `llama3.3:70b-instruct-q4_K_M` (420s timeout), writes decisions back to intel_buffer. It runs 24/7, not just the 2am-6am window.
- **70B timeout spiral — FIXED Aug 11 with idle-skip guard.** Root cause of the "70B error: timed out" every cycle: meghan_alpha.py queried the 70B on EVERY cycle even when all inputs were empty (0 intel, 0 A2A, 0 redis) → on a loaded box (llama-server ~500% CPU, MSV scrapers, AnythingLLM) it always hit the 420s timeout: 159 timeouts/24h, 425s cycles, 0 decisions since Aug 5. Patch: `idle_skip = not pending and not a2a_context and not redis_context` guard + `elif not idle_skip:` on the error-count branch. Backup `/root/meghan_alpha.py.bak-20260811-1736`. Verified: idle cycle 425s → 5.4s, journal shows `Idle (intel/A2A/redis all empty) — skipping 70B query this cycle`. 70B warmup responds OK at restart — model is alive; timeouts were load-induced. Editing note: file uses Python 3.12+ f-string syntax (nested quotes) → hermes venv python 3.11 CANNOT py_compile it; verify via md5 compare + journalctl after restart.
- **4am LLM failure → no money report:** The 5am mechanical run (`run_meghan_ceo_dream.py`) checks if `reports/meghan_money_YYYY-MM-DD.md` exists. If missing, it generates a mechanical fallback with daily flips + revenue streams. This ensures Brian always has a money report even if the LLM provider is down. FIXED 2026-07-05.
- **Grading engine `description` column bug:** The SQL query references `description` but the table uses `body_text`. Must match the actual column name. FIXED 2026-07-05.
- **Category-fallback inflation:** The grading engine's `estimate_by_category()` multiplies price by 1.2-1.4x, making everything look like a deal. We cap category-fallback items at "Good Deal" max — only pattern-matched items get Insane/Steal. Category-fallback items also get `deal_flags = {"graded_by": "category_fallback"}`. FIXED.
- **Tier naming mismatch:** The grading engine returned lowercase ('insane', 'steal') but DB used Proper Case ('Insane', 'Steal'). Standardized to Proper Case everywhere. FIXED 2026-07-05.
- **Mac Mini/Pro overvaluation:** The old `mac (?:mini|pro)` pattern assigned $900 to all Macs. SPLIT into year-based patterns (2018+/M-series → $350-900, older → $50-150 for Mini, $100-300 for Pro). FIXED 2026-07-05.
- **Empty boxes:** "Mac Mini M4 Empty Box" at $20 matched hardware patterns. Filter `title !~* 'box only|empty box|box for'` in daily_flips.py. FIXED 2026-07-05.
- **Duplicate listings:** Same item posted in multiple cities creates duplicate entries. The flips query doesn't deduplicate yet.
- **OpenClaw cron Telegram spam:** OpenClaw cron jobs with `sessionKey` containing `telegram:direct:<chat_id>` silently deliver every run to Brian's phone. Disable them and replace with Hermes crons (`deliver: local`). Lyra's `lyra-workflow-cycle` and `gamma-pipeline-healthcheck` were disabled 2026-07-05 for this reason. See `openclaw-infrastructure` skill for the fix.
- **Restart didn't stick:** `lyra_watchdog.py` detects when a service was restarted last cycle but is still dead. After 3 cycles → escalates to Altair, 5 → Meghan, 7 → Brian (one line).
- **Meghan's mechanical script references nonexistent columns** (`graded_at`, `grade`) in some queries — those sections silently fail.
- **Live source of truth = journalctl, NOT /var/log/meghan-strategist.log (Aug 17).** The /var/log file is from an OLD process run and goes stale; the systemd service writes to journal (`journalctl -u meghan-alpha.service -n 30 --no-pager`). Diagnosing from the stale file produces false "still blind" reports. Check the journal for `Cycle #N — connected to PG` + A2A heartbeat current (hub `agents/list`) for true liveness. Running ≠ producing.
- **systemd env duplicate trap (Aug 17):** the meghan-alpha unit can carry BOTH `Environment=PG_DB=leads_db` AND `Environment=PG_DB=ecosystem_central` — systemd last-wins, effective DB is the LAST line. If a log mentions "database leads_db does not exist", verify which env line wins before "fixing" the DB. Observed: effective PG_DB=ecosystem_central, journal shows "connected to PG" fine.
- **"Blind" Meghan = nobody feeds her (intel_buffer target mismatch, Aug 17).** When she logs `0 intel items pending` / `Idle (intel/A2A/redis all empty) — skipping 70B query` for hours, check `SELECT source_agent, target_agent, COUNT(*), MAX(created_at) FROM intel_buffer GROUP BY 1,2;`. Observed: ALL 41 rows were her own `meghan-alpha → meghan-ceo` outputs; ZERO rows target `meghan-alpha` or `all` — the feed path is fine, the producers are gone. Feed test: INSERT a row targeting `meghan-alpha` (needs postgres superuser; successbrian lacks INSERT on intel_buffer) → next cycle logs `1 intel items pending` → feed proven working.
- **A2A feed test gotcha (Aug 17):** `message/send` payload must be a dict (`{"priority":2,"subject":"...","body":"..."}`); a bare `message` string stores an empty payload and may not surface. `message/poll` CONSUMES messages (observed: message gone after one poll) — if you poll to verify, Meghan's next cycle sees nothing. Send, then DON'T poll; check her journal instead.
- **A2A poll param is `agent_id`, not `agent`/`recipient` (Aug 19).** `message/poll` with `{"agent":"altair"}` or `{"recipient":"altair"}` returns `-32004 "Agent not found"`. Working key is `{"agent_id":"altair"}` → `[]` when empty. Every other agent in the fleet already uses `agent_id` (see `a2a-poll-check-jul26.py`, `fresno-cycle-*.py`). The `agent/altair/messages?status=pending` REST route and `messages/list` RPC do NOT exist — only `message/send` and `message/poll` are live.
- **Duplicate money-opportunity rows (Aug 19, FIXED).** `find_money_velocity()` in `meghan_ceo_dream.py` re-inserted the same `high_volume_source` row every mechanical run (2am/3am/5am) because the top source is identical across same-day runs. Result: `meghan_money_opportunities` grew 22 rows / 18 distinct, `msv_no_email produced 5792` appearing 3×. Fix: added `opportunity_exists()` dedup guard keyed on `(category, opportunity) AND reviewed_at IS NULL` before the INSERT; marked 4 pre-existing duplicates `reviewed_at = NOW()`. Pattern: any INSERT in a no_agent cron running multiple times/night must dedupe against the unreviewed queue — this table has no unique constraint.
- **LLM 503 starvation (Aug 17):** even with a working feed, Meghan produced no decisions because every cycle 503'd: `70B HTTP error: 503 {"error":"server busy, ... maximum pending requests exceeded"}`. Root cause: `qwen25_only_daemon.py` (6 workers on local Ollama qwen2.5:7b, processing 1M+ people.tasks enrichment backlog growing ~130k/day) saturates all 4 Ollama slots (llama-server ~700% CPU on port 43911), so Meghan's same-model calls always 503. Diagnose: `curl -s http://127.0.0.1:11434/api/ps` (loaded models) + `journalctl -u ollama.service --since "10 min ago"` (slot print_timing = saturated). Options (Brian decision): point Meghan at a quieter model (qwen3:8b / gemma4:12b spawn her own slots), cap daemon workers at 2, or leave as-is.
- **jawa.gg MV poisoning inflates daily_flips (Aug 19, FIXED at report layer).** 126 of 137 active Insane/Steal listings are `source=jawa.gg` with poisoned market values (RTX 5080→$3300, RTX 4060→$900 — both ~2x real street). Result: `daily_flips.py` was surfacing $26,704 of FAKE profit. Fixed by adding `AND source <> 'jawa.gg'` to the flips query → real flips now $2,661. This is a STOPGAP — the upstream grading engine still assigns jawa.gg its inflated MV (2am shift flagged as #73, still un-actioned). `marketplace_listings` has zero NULL sources (safe to use `<> 'jawa.gg'`).
- **liquidationelite 'pallet' category poisons daily_flips (Aug 22, FIXED at report layer).** Same MV-poisoning disease as jawa.gg, different source — `liquidationelite` = 96 active listings, 100% `category='pallet'`, ALL with uniform 50% discount (market_value = exactly 2× price = manifest MSRP, not real comps). DealsDesk flagged it Aug 20 ("96 listings, ZERO purchased, 230% fake margins"), Meghan rescinded pallet green-lights Aug 21, but `daily_flips.py` was STILL surfacing 9 pallets as the top 3 flips ($2000/$1600/$1350 = $7,030 phantom profit of $11,652 total). Fixed with `AND lower(category) IS DISTINCT FROM 'pallet'` (NULL-safe) + `pallet` added to the title exclusion regex. Lesson: **MV-poisoning is migratory — guarding one source (`source <> 'jawa.gg'`) does NOT catch the next source; the durable filter is the `category='pallet'` signal, not the source name.**
- **daily_flips.py tier summary counted legacy 'S'/'SNATCH' (Aug 19, FIXED).** The summary block matched `"\tS\t"` and `"\tSNATCH\t"` but the query's tiers are non-normalized — `deal_tier` has 23 distinct values including 'S' (letter-grade), 'Insane', 'Steal', 'STEAL', 'GOOD', etc. Replaced with a tier_counts dict over the 6th tab-field so it reports whatever is actually present (today: "6 Steal, 4 S").
- **daily_flips.py tier FILTER was case-sensitive → missed real deals (Aug 20, FIXED).** The `WHERE deal_tier IN ('S','SNATCH','Steal','Insane')` filter silently dropped the uppercase `STEAL` rows (6 active: 2× SK Hynix 32GB ECC server RAM, 4× Tesla M40). The "Standardized to Proper Case" fix from 2026-07-05 did NOT stick — `deal_tier` still holds mixed case (Steal 60 vs STEAL 6, plus S/SNATCH/GOOD/DROPPED/FAIR/WATCH/SKIP/HOT from ≥6 grading schemes; see `dealsdesk-ecosystem` skill §"no normalization layer"). Fixed with `lower(deal_tier) IN ('s','snatch','steal','insane')` — any future tier-filter query MUST lowercase both sides. Verified: flips 17→19, potential profit $10,706→$10,866.
- **meghan-money-evaluation `deliver: telegram` silently dropped the report (Aug 19, FIXED).** The 4am LLM eval was set `deliver: telegram` but the telegram platform is NOT configured → every 4am run's output was discarded ("Delivery failed: platform 'telegram' not configured/enabled"). No money report for Aug 18–19. Fixed: `hermes cron edit 7a2718f4df7b --deliver local`.
- **5am fallback hour-gated `if now.hour == 5` (Aug 19, FIXED).** `run_meghan_ceo_dream.py::main()` only called `check_and_fallback()` when `now.hour == 5`. When the 5am cron tick fires DELAYED (gateway catch-up — today it ran 06:48), `now.hour == 6` skipped the fallback → no report. Changed to `now.hour >= 5` so a late 5am tick still generates the fallback.
- **`scripts/` is a symlink → `/home/agents/workspace` (Aug 19).** `run_meghan_ceo_dream.py` and the cron `Script:` entries resolve under `/home/agents/workspace`, NOT the skill dir. `daily_flips.py` actually lives in `skills/devops/meghan-ceo-dream-cycle/scripts/` and was MISSING from `scripts/` — causing "_Could not generate flips report._" in the fallback. Fixed by symlinking `scripts/daily_flips.py` → skill path.
- **wed-thu-meghan-730pm referenced nonexistent `created_at` (Aug 19, FIXED).** Its prompt queried `meghan_money_opportunities WHERE created_at > ...` but the column is `discovered_at`. Corrected via `hermes cron edit fe4bd50aeb3f --prompt`.
- **money-opportunity dedup root cause (Aug 19, FIXED).** The `opportunity_exists()` guard keyed on `(category, opportunity)` but the `high_volume_source` opportunity string embeds the daily lead count ("Top lead source: X produced NNNN leads yesterday"), so each day's row was a distinct string and never deduped — 19 unreviewed near-dupes accumulated. Fixed in `meghan_ceo_dream.py::opportunity_exists()`: for `high_volume_source`, strip the count via regex and match on the source-name prefix (`LIKE 'Top lead source: {source} produced %'`) instead of exact string equality. Also consolidated the 19 existing dupes down to 5 canonical rows (one per source) by marking the older ones `reviewed_at = NOW()`.
- **4am LLM eval output lands in cron/output, NOT reports/ (Aug 24, RECOVERED).** The `meghan-money-evaluation` cron (7a2718f4df7b, `deliver: local`) runs as a normal LLM agent — its final text response is captured to `cron/output/7a2718f4df7b/<timestamp>.md`, NOT to `reports/meghan_money_YYYY-MM-DD.md`. Meanwhile the 5am mechanical fallback (`run_meghan_ceo_dream.py::check_and_fallback`) only checks `reports/meghan_money_{today}.md`, so when the 4am eval runs LATE (DeepSeek latency — today 04:04→05:44, 16 API calls, some 47-53s each), the 5am fallback fires FIRST (05:00) and writes a stale "eval did not run" report that masks the real eval. The 6:30 morning bus report reads `reports/`, so Brian sees the stale fallback, not the real ROI tiers + fires. **Recovery:** grep the eval's final response from `cron/output/7a2718f4df7b/<today>.md` (tail after the `## Response` marker) and promote it into `reports/meghan_money_{today}.md`. **Durable fix needed:** either have the 4am eval prompt write to `reports/` explicitly, or make `check_and_fallback` ALSO check the cron output dir and not declare "did not run" when the eval is merely still in flight / finished late. The current `now.hour >= 5` gate means the 5am tick fires the fallback even while the 4am eval is mid-run.
- **SBOS action_items live in `ecosystem_central.public.action_items`, NOT `llm_trainer.altair.action_items` (Aug 31, FIXED).** The `fallback_providers_validator.py` (task #173) wrote its alert rows to `llm_trainer.altair.action_items` with columns `(title, worker_type, priority, category, description, created_at)` — that table DOES NOT EXIST in llm_trainer, so the write silently failed. The real SBOS table is `ecosystem_central.public.action_items` (282 rows) with canonical columns `(description, domain, priority, worker_type, status, created_at, created_by)`. `altair.action_items` in ecosystem_central is a DIFFERENT (older, 17-row) table with `(issue_id, action, owner, deadline, status, huddle_session_id)` — do not confuse the two. Rule: any script writing SBOS/action-items must target `ecosystem_central.public.action_items` and dedup against pending items to avoid daily-run pile-up.
- **Orphaned enforcement scripts (Aug 31, FIXED).** `fallback_providers_validator.py` existed for weeks but was never scheduled — no cron referenced it, so "enforcement" never ran. Symptom: task #173 marked "pending" with a script already on disk. Check: `hermes cron list | grep -i <name>` AND grep `cron/jobs.json` for the script filename. If absent, the script is a dead artifact — wire it (`hermes cron create "<schedule>" --name <name> --no-agent --script <file>` + symlink into `~/.hermes/scripts/`).

## Ecosystem Health & Self-Improvement

Beyond Meghan's dream cycle, two supporting systems keep the pipeline healthy:

### Daily Health Check (1am)
`scripts/ecosystem_health.py` — runs as `altair-ecosystem-health` cron (`0 1 * * *`, no_agent=true). Checks:
- All gateways (A2A hub, OpenClaw, Hermes) — are they up?
- Pipeline throughput — completed/failed tasks in last 24h, stale tasks >24h
- Grading quality — pattern match rate, tier distribution
- Disk space, training processes
- Records metrics to `llm_trainer.altair.ecosystem_health` for trending
- Flags issues with priority (critical/high/medium)

### Weekly Self-Improvement (Sunday 3am)
`scripts/weekly_improvement.py` — runs as `altair-weekly-improvement` cron (`0 3 * * 0`, no_agent=true). Analyzes:
- **Unpatterned clusters** — finds common titles without market values, suggests new MARKET_VALUES entries
- **False positives** — flags overvalued patterns (old Macs, empty boxes) with suggested fixes
- **Trending** — pattern match rate over 7 days (improving/declining/stable)
- Outputs actionable suggestions for `grading_engine.py` MARKET_VALUES

The pattern: health check catches fires, weekly improvement prevents future fires by expanding the grading engine's knowledge.
