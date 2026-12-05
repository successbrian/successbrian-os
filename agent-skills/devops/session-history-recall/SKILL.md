---
name: session-history-recall
description: Recall past Brian requests without session_search flooding.
category: devops
tags: [session-search, memory, recall, context, altair]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Session History Recall

**Trigger:** Brian asks "what did I ask you to research/do recently", "what was that", "where did we leave X", or I need to reconstruct prior context before answering.

**Why this exists:** In the Altair profile, naive `session_search` FTS queries flood with cron-session results because cron jobs (monetization-manager-heartbeat, dealsdesk-*, blog-specialist-8am, social-architect-8am, playbook-landing-builder, etc.) are far more numerous and verbose than the handful of real CLI conversations — each cron run embeds a huge skill body, so they dominate the index. A session can waste 20+ tool calls getting only cron noise.

## Recall Order (fast → slow)

1. **Daily memory files first.** Read `~/.hermes/profiles/altair/memory/YYYY-MM-DD.md` (today + yesterday) and `~/.hermes/profiles/altair/MEMORY.md`. Small and frequently contain the distilled answer. Topical `.md` files in the profile root (`money_ideas_*.md`, `*_scout_results.md`, `options_scout_results.md`, `seo_hard_questions_*.md`, etc.) are also fast, high-signal lookups.
2. **Browse recent sessions.** `session_search()` with no args lists recent sessions; `source: cli` entries are the real Brian conversations (cron entries are `source: cron`). Then READ a specific one with `session_search(session_id=...)`.
3. **Targeted FTS as last resort** — only with the anti-flood flags below.

## Where Session History Actually Lives (stable)

- `~/.hermes/profiles/altair/state.db` — the REAL session store (WAL mode, multi-GB). This is what `session_search` reads.
- `~/.hermes/profiles/altair/sessions/` — raw transcript dumps named `request_dump_<sessionid>_<date>.json` (recent ones live here; grep these when session_search is too noisy).
- `~/.hermes/sessions/hermes.db` — **LEGACY / EMPTY (0 bytes).** Old default-profile store, NOT the altair store. Do not waste time here.
- `~/.hermes/profiles/altair/memory/` — daily notes; `~/.hermes/profiles/altair/MEMORY.md` — profile long-term memory (distinct from the injected system-prompt memory).

## Anti-Flood Flags for session_search

When FTS is unavoidable, combine:
- `role_filter='user'` — search only user messages (the actual requests), cutting cron-skill noise.
- `sort='newest'` — bias to recent.
- After a discovery hit, use READ/SCROLL shapes (`session_id` + `around_message_id`) rather than more queries.

## Pitfalls

- **Do not fire repeated generic FTS queries** like "income idea research money" expecting a clean hit — that is exactly what floods with cron results. Use the recall order above.
- **A recent-session browse only shows ~3 sessions.** To go further back, use `query=` with `sort='newest'` plus `role_filter='user'`.
- **"recently" is ambiguous** — Brian uses it loosely (same day OR up to a few weeks). When the recall answer is genuinely ambiguous, state the best candidate plainly and list the other recent candidates in one line so he can correct you; do not silently commit to one.

## Example (from a real recall)

Brian: "recently wanted you to research a new income idea for me. what was that?"
Fast path: `money_ideas_sep3_2026.md` + the `sports-betting-revenue` skill (full report + dedicated skill, Aug 8) gave the answer with no FTS. Options-trading (idea #102, Aug 26) and rural plumber dispatch / steadyperson.com were the other nearby candidates.
