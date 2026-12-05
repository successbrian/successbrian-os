---
name: autonomous-worker-pattern
description: "Build 3-tier workers: classify, search, answer autonomously."
version: 1.0.0
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Autonomous Worker Pattern

How to build self-running AI workers that classify tasks, route to the right backend, and execute without human intervention. Used by Vera (Gemini search worker) and SBOS (task execution daemon).

## The 3-Tier Architecture

Every autonomous worker follows this pattern:

```
Agent posts task → Worker polls table → Classify → Route → Execute → Store result → Notify agent via A2A
```

### Tier 1 (FREE): Web Search + LLM
- DuckDuckGo (`ddgs` Python package) for web search — no API key, no quota
- Feed top 3-5 results as context to any LLM (Gemini, Groq, or Sonic)
- Zero cost, handles 80% of questions
- Fallback: if DDGS returns empty, use bare LLM

### Tier 2 (GROUNDED): Google Search via Gemini
- Requires `GEMINI_API_KEY` and monthly quota (5,000/month free)
- Use `tools: [{"google_search": {}}]` in Gemini API call
- Reserve for time-sensitive queries (news, prices, "right now")
- Queue via `gemini_search_queue` table, Vera processes every 3 minutes

### Tier 3 (BARE): Direct LLM
- Pure code, math, logic — no search needed
- Route based on prompt classification

## Prompt Classification

```python
GROUNDING_SIGNALS = ['today', 'right now', 'latest', 'current', '2026', 
                     'stock price', 'weather', 'news about', 'find me']

CODE_SIGNALS = ['write a function', 'debug', 'code', 'python', 'algorithm', 
                'implement', 'refactor']

def classify_tier(prompt):
    lower = prompt.lower()
    if any(s in lower for s in GROUNDING_SIGNALS): return 2
    if any(s in lower for s in CODE_SIGNALS): return 3
    if re.search(r'\d+\s*[\+\-\*\/\^]\s*\d+', prompt): return 3  # bare math
    return 1  # default: web search
```

## Anti-Sprawl Rule & Five-Core-Worker Consolidation (Sep 13, 2026)

**If creating >7 worker goals, STOP and consolidate.**

The session that created 31 goals (83-113) then collapsed to 5 (130-134) proves the pattern:
- 17 individual agent goals cancelled (social, SEO, video, AnythingLLM, librarian, CRM, podcast, newsletter, community, deal sourcing, infra provisioning, A2A health, MLM downline, compliance, model optimizer, lead enrichment, affiliate/JV)
- 5 core workers absorb all capabilities with shared orchestration
- Each core worker has clear boundaries, single owner, 3 projects / 9 tasks max

### The 5 Core Workers (Production Architecture)

| Worker | Goal ID | Purpose | Owner |
|--------|---------|---------|-------|
| **1. Orchestrator** | 130 | Discovery + revenue scoring + routing. Event-driven (Redis pub/sub) with 15-min heartbeat fallback. Escalates to Altair ≥90%. | altair |
| **2. Executor** | 131 | Actually fixes things: SSH/sudo, Proxmox, Ansible, fix pattern library. | altair |
| **3. Content Suite** | 132 | Single agent, 6 outputs: SEO, Social, Video, Newsletter, Podcast, Community. | altair |
| **4. Knowledge Curator** | 133 | Intel ingestion + contradiction resolution + freshness + AnythingLLM + Obsidian. | librarian |
| **5. Revenue Suite** | 134 | Pipeline monitor + Affiliate/JV tracker + Contact CRM + revenue prediction. | meghan-alpha |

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

## A2A Notification

Send results via A2A hub:

```python
requests.post("http://100.118.196.66:18087/", json={
    "jsonrpc": "2.0",
    "method": "message/send",
    "params": {
        "from": "worker-name",
        "to": agent,
        "subject": "Task complete",
        "body": result_text
    },
    "id": 1
})
```

Method is `message/send` with `from` and `to` fields. Returns `{"result": {"sent": true}}`.

## Pitfalls

- DDGS rate limiting: occasional empty results. Always have bare-LLM fallback.
- Gemini grounding quota: 5,000/month shared across ALL models. Track via `gemini_quota_state`.
- Classify before search: don't burn grounding quota on questions DDGS can answer.
- A2A message/send: must use `from` not `senderId`. Hub v3.0.0 only.

## Key Files

- `/home/successbrian/scripts/vera_gemini_worker.py` — reference implementation
- `/home/successbrian/scripts/sbos_worker.py` — task execution daemon
- `/home/successbrian/scripts/send_tg.py` — Telegram delivery (Bot API, not polling)
- `/home/successbrian/scripts/gemini_quota.py` — quota tracking CLI

## Database Tables

- `public.gemini_search_queue` — pending search tasks
- `public.gemini_quota_state` — monthly grounding quota tracker
- `public.gemini_grounding_usage` — per-request audit log
- `public.fleet_knowledge` — completed Q&A for all agents
- `public.action_items` — SBOS task queue
