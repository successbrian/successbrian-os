# Decision Gate — Consult AnythingLLM Before Deciding (Aug 19, 2026)

Enforcement of the PRIME DIRECTIVE (AnythingLLM = Brian's documented wishes). Every
proposed decision should pass through a consistency gate before it binds.

## The Pattern

```
proposed decision
   -> RETRIEVE  Brian's docs on the topic
   -> JUDGE     550B free compares decision vs docs -> AGREE / DISAGREE / UNKNOWN
   -> ROUTE     AGREE: proceed.  DISAGREE: STOP + escalate to Brian.  UNKNOWN: flag knowledge gap.
```

## Script

`/home/agents/workspace/scripts/decision_gate.py`

```bash
python3 decision_gate.py --topic "training queue" --decision "freeze training until GPU" --dry-run
python3 decision_gate.py --topic "model routing" --decision "route all LLM through Kilo 550B"
```

Functions: `retrieve(topic, top_k)` (keyword search, filename/title first), `judge(decision, docs)`
(550B -> AGREE/DISAGREE/UNKNOWN JSON), `escalate(topic, decision, result)` (write brian_decisions),
`gate(topic, decision, top_k, dry_run)` (orchestrates + routes).

## Escalation — altair.brian_decisions

`escalate()` INSERTs a row into `altair.brian_decisions` (columns: `decision_id`, `question`,
`context`, `answered_at` NULL = pending). This table was EMPTY (0 rows) before this work — the
escalation path existed as schema but nothing ever wrote to it. That was the "decisions never reach
Brian" gap. GAP REMAINING: nothing READS brian_decisions and surfaces it to Brian (Telegram/briefing
surfacer not built yet).

## AnythingLLM Query Mechanics (critical — get these paths right)

- **69K raw docs** (full text, JSON with `pageContent`): `/home/successbrian/anything-llm/storage/documents/custom-documents/`
- **LanceDB vectors** (semantic search, tables = workspace slugs): `/home/successbrian/anything-llm/storage/lancedb/`
- **Running server** (port 3001): uses `/home/successbrian/anything-llm/server/storage/` (smaller ~35K index)
- **DUAL-DB SPLIT**: the running server's RAG (API `mode=query`) returns 0 sources for the 69K docs
  because its vector store is at the old path. `agent_rag_pipeline.py` reads the OLD lancedb directly.
- **Vector search is broken** (as of Aug 19): system `python3` fails `import lancedb` with
  `numpy.lib._histograms_impl` missing. `decision_gate.py` therefore falls back to **ripgrep keyword
  retrieval** (`rg --files` for title matches first, then `rg -l` for content). Fixing numpy unlocks
  `agent_rag_pipeline.py`'s `<2s` `fast_search()` for real semantic retrieval.

## Judge LLM

`nvidia/nemotron-3-ultra-550b-a55b:free` via the Kilo gateway `http://localhost:11436/api/generate`
(OpenAI-style `/v1/chat/completions` also served). Prompt asks for ONLY-JSON `{"verdict","reason","conflict"}`.
Robust parse: `text.find("{\")` then `re.search(r"\{.*\}", text, DOTALL)` — do NOT split on a reasoning-tag
string (a prior `text.split("", 1)` on an empty separator was a latent `ValueError`).

## Key Improvements from This Session (Aug 19 2026)

### 1. Enhanced Retrieval Scoring Algorithm
Prioritizes title matches with term frequency scoring instead of simple presence:
```python
# Prioritize title matches with term frequency scoring
title_scores = {}
for f in title_files:
    base = os.path.basename(f).lower()
    score = sum(1 for t in terms if t in base)
    title_scores[f] = score
# Sort by score descending
sorted_title = sorted(title_files, key=lambda f: title_scores.get(f, 0), reverse=True)
```

### 2. Deterministic Judge Prompt Engineering
Reduced non-determinism with explicit instructions:
- Current State vs Future Plans: Judge based on documented current state, not future roadmap
- Explicit vs Implicit: Only contradict EXPLICIT statements, not implied preferences
- Role Assignments: Explicitly assigned roles (e.g., 'Big-context CPU inference') define current state
- Temperature=0 for maximum determinism

### 3. Robust JSON Parsing Maintenance
Handles LLM reasoning prefixes and extracts JSON reliably:
```python
text = (resp.get("response") or "").strip()
brace = text.find("{")
if brace > 0:
    text = text[brace:]
m = re.search(r"\{.*\}", text, re.DOTALL)
if not m:
    return {"verdict": "UNKNOWN", "reason": f"unparseable judge output: {text[:200]}"}
```

## Full Design Doc

`/home/agents/workspace/DECISION_ORCHESTRATION_DESIGN.md` — the 6-component architecture
(source-of-truth, decision gate, escalation, learning loop, day-to-day delta, research trigger)
+ build order.