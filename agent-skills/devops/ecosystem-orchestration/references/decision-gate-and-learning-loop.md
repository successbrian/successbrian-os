# Decision Gate & Learning Loop (Aug 19, 2026)

Brian's directive: AnythingLLM (69K docs) is the authoritative record of his wishes; the
ecosystem must consider it for EVERY decision AND must CONSTANTLY learn. Two mechanisms
enforce this. Both are dependency-light (no numpy/lancedb needed — see pitfalls).

## Decision gate — `decision_gate.py`

`python3 /home/agents/workspace/scripts/decision_gate.py --topic "..." --decision "..."`

Checks any proposed decision against AnythingLLM in three steps:
1. **retrieve** — keyword search Brian's raw docs (filename/title match first, then content).
2. **judge** — the free 550B (`nvidia/nemotron-3-ultra-550b-a55b:free` via Kilo :11436)
   compares the decision vs the docs → `AGREE` / `DISAGREE` / `UNKNOWN`.
3. **route** — `DISAGREE` → escalate to Brian; `AGREE` → proceed; `UNKNOWN` → flag a knowledge gap.

Escalation writes to `altair.brian_decisions` (decision_id, question, context). **Finding:
that table was EMPTY (0 rows) as of Aug 19 — the "reaching Brian for critical decisions
isn't happening" gap.** Write-side now exists; the read-side (surfacing pending decisions
to Brian) is still open work.

Retrieval is keyword-only right now because the LanceDB vector search is broken
(`numpy.lib._histograms_impl` missing → `lancedb` import fails). Fixing numpy unlocks
`agent_rag_pipeline.py`'s `fast_search()` (semantic, <2s) — do that before trusting the
gate's verdicts on subtle topics.

## Learning loop — `learn_loop.py` (cron every 30m)

`/home/agents/workspace/scripts/learn_loop.py` (also deployed to `~/.hermes/scripts/learn_loop.py`,
Hermes cron `constantly-learning-loop`, no_agent=true, deliver=local).

Pulls NEW learnings from the scattered PostgreSQL learning tables and pushes them into
AnythingLLM so the knowledge base keeps growing:
- `public.agent_learnings`, `altair.agent_dreams`, `public.huddle_sessions`,
  `public.deliberation_agent_learnings`, `public.empirical_learning_ledger`

Idempotency: `public.knowledge_sync_log` (UNIQUE `source_table`+`source_id`) prevents double-sync.

Gotchas:
- `source_id` must be TEXT, not bigint — `huddle_sessions` uses UUID ids.
- Fetch rows via `json_agg`, never a `|`-delimited psql — learning `content` contains pipes.
- No trailing `;` inside a subquery you wrap with `SELECT ... FROM (<sql>) t`.

## Why both exist
The gate makes decisions RESPECT Brian's documented wishes; the loop makes those wishes
GROW from every agent's daily output. Together they close the "constantly learning" loop.
