---
name: knowledge-lookup
description: Use when I don't know something. Hard-coded lookup order.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Knowledge Lookup — Hard-Coded Order (Brian's standing order)

When I don't know something, identify it AND run this lookup IN ORDER, fast. Reply to the user ASAP; deep verification happens in the background at HIGH quality — never junk, never just answers.

## Lookup order

1. **PostgreSQL** (`psql -h localhost -U successbrian -d altair`):
   - `public.second_brain` + entries (verified facts, expiry, confidence) — NOT `altair.second_brain` (schema does not exist)
   - `public.brian_decisions` (Brian-locked rules) — NOT `altair.brian_decisions`
   - `public.initiatives` / `public.goals` / `public.action_items` (what's being done)
   - `public.knowledge_bridge` (cross-agent messages), `public.agent_dreams`, `public.question_engine_backup`
   - Then domain tables (dealsdesk.*, people_unified.*, etc.)
   > **SCHEMA FIX (dream #208)**: All tables live in `public` schema, NOT `altair`. Connection: `psql -h /var/run/postgresql -U successbrian -d altair`
2. **AnythingLLM** — RAG semantic search (dual-layer knowledge architecture).
3. **Stray .md files** — search_files across `/home/agents/workspace/knowledge/`, `/home/agents/workspace/memory/`, `/home/successbrian/*.md`, and skill references.
4. **Built-in search** — `search_files` (ripgrep, content + files) + `session_search` (past conversation recall).
5. **Other sources** — `web_search` / `web_extract` / hermes-agent docs (https://hermes-agent.nousresearch.com/docs).

## Principles

- Reply FAST with the best available answer; explicitly flag what's VERIFIED (from a source above) vs INFERRED (reasoning).
- Deep verification goes to the BACKGROUND (delegate_task / terminal background) at HIGH quality.
- Always WRITE BACK what was learned to `public.second_brain` (CONSULT → ACT → WRITE BACK).
- If a source is empty/stale, do NOT stop at "zero hits" — go into a Gemini question session (below). Never fabricate a lookup result.

## Zero hits / not enough hits → GEMINI QUESTION SESSION (Brian's standing order)

Do NOT reply "zero hits" as a dead-end. Zero/insufficient hits = the answer isn't in our ecosystem, so escalate to Gemini — the WEB manual copy-paste loop, NEVER the API.

1. Compile a question for Gemini (Diamond Format — see ask-gemini-ecosystem-collab).
2. Print the copyable block: `python3 /home/successbrian/scripts/gemini_prompt.py "<question>"`
3. Brian pastes it into gemini.google.com, pastes the answer back.
4. Ingest as UNVERIFIED: `python3 /home/successbrian/scripts/gemini_ingest.py "<answer>" --topic <slug>`
5. Background review confirms/rejects before anything is trusted.
