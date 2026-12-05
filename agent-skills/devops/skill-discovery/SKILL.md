---
name: skill-discovery
description: "Daily find new agent skills to expand SBOS."
version: 1.0.0
author: Altair / SuccessBrianOS
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [skill-discovery, daily-scan, gemini, auto-stub, ecosystem-growth]
    related_skills: [daily-deep-research, ecosystem-orchestration, gemini-ecosystem]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Skill Discovery — Daily Ecosystem Growth

**Trigger:** Every day at 5am CT (cron). Find new agent capabilities SBOS
could use, have Gemini evaluate them, auto-stub the top 3.

**Authority:** skill-discovery (automated). Brian reviews stubs.

---

## The Loop (daily)

```
1. SCAN LOCAL  → knowledge_bridge friction + pipeline_health issues
2. SCAN REMOTE → GitHub trending, HN, r/LocalLLaMA, Anthropic/OpenAI blogs
3. EVALUATE    → Gemini scores each (0-10) on SBOS relevance
4. AUTO-STUB   → relevance >= 7.0 → SKILL.md created in altair/skills/
5. REPORT      → top 3 ideas to Brian via Telegram
```

---

## Tools

### `skill_discovery.py`

```bash
cd /home/dealsdesk/scripts

# One-time
python3 skill_discovery.py init-tables

# Daily scan (local only)
python3 skill_discovery.py scan

# Lighter scan (friction + health only)
python3 skill_discovery.py quick

# List what we've stubbed
python3 skill_discovery.py list-stubs
```

**DB table:** `public.skill_discoveries` (source, title, gemini_evaluation,
proposed_skill_name, sbos_relevance_score, status, stub_path).

### External scan (in cron prompt)

Uses `web_search` to find 3-5 new external capabilities per day, records them
manually, evaluates via Gemini, auto-stubs.

---

## SBOS Context (for Gemini evaluation)

When evaluating a discovery, Gemini is told:
- 16 Hermes agents (dealsdesk, oliabo, vera, mavity, meghan, lyra, altair, etc.)
- 205M-row people_unified PostgreSQL database
- 241 ecosystem_central tables (leads, money_flow, content_ideas, etc.)
- Daily deep-research cron (picks top 4 money-making ideas)
- Monetization Manager (heartbeat every 30m)
- AnythingLLM for long-term memory
- n8n for workflow automation
- 14 agents that submit research ideas
- SearXNG for web search (flaky, being replaced)

---

## Stub Format

Each auto-stub is a minimal SKILL.md with:
- name (kebab-case)
- description (1-sentence)
- problem_solved
- dependencies
- Next steps (review → flesh out → implement OR reject)

Stubs go to `/home/successbrian/.hermes/profiles/altair/skills/{name}/SKILL.md`.

---

## Pitfalls

- **DB schema assumptions** — verified 2026-08-27: knowledge_bridge uses
  `message`/`source_agent`/`target_agent` (not payload/source/target);
  pipeline_health uses `period`/`check_time`/`sources_error`. Don't assume.
- **Gemini API may be unavailable** — heuristic fallback scores by keyword
  overlap. Good enough to surface obvious wins; replace with real API when
  key is configured.
- **Don't stub low-relevance** — threshold 7.0 prevents skill directory bloat.
- **Stubs are not skills** — they need flesh-out (triggers, steps, pitfalls,
  verification) before they become useful. Brian reviews and approves.

---

## Verified (Aug 27 2026)

- `skill_discovery.py` 30/30 ad-hoc checks pass
- End-to-end: scan → evaluate → stub → list works
- Schema-correct: queries match real knowledge_bridge + pipeline_health
- idea #119 in queue: "Build autonomous skill-discovery system" (altair, high)
- Cron `skill-discovery-daily` created (5am CT, 2026-08-28 first run)