# Deep Research Worker

Multi-step research system that chains model calls: search → deep read → micro-writeups → merge → critique → verify → final. Mimics how Kimi K2.5 and MiniMax M2.5 do deep research.

## Script

`/home/successbrian/.hermes/profiles/altair/scripts/deep_research_worker.py`

## Pipeline

```
1. Search  → SearXNG (5 results)
2. Deep read → Each source → Micro-writeup (model call per source)
3. Merge  → All writeups → Coherent draft
4. Critique → Devil's advocate → Weak points
5. Verify  → Search on weak claims → Correct draft
6. Final   → Polished document
```

## Usage

```bash
# With DeepSeek API (fast)
python3 deep_research_worker.py "What makes a good Oliabo prospect?"

# Toggle to local inference
# Set USE_LOCAL = True at top of script for Gemma 4 12B on Ollama
```

## Model Config

The script has a `USE_LOCAL = False` flag. When False, uses DeepSeek API (fast, costs credits). When True, uses Ollama at `http://localhost:11434` with Gemma 4 12B (free, slow, ~4-5 tok/s on CPU).

## Each Step's Role Prompt

### Step 1 — Deep Read
System prompt casts the model as a research analyst extracting only what's relevant to the question. Output: 2-3 paragraph micro-writeup with specific facts, numbers, quotes. Notes contradictions.

### Step 2 — Merge
System prompt casts as a synthesis specialist. Merge all micro-writeups into a single coherent document organized by themes. Preserves facts, notes source agreement/disagreement.

### Step 3 — Critique
System prompt: "ruthless devil's advocate." High temperature (0.7). Task: find every weakness, question assumptions, demand evidence, find missing perspectives. This is the most important step — it's what makes the final product strong.

### Step 4 — Verify
Takes critique questions, runs SearXNG searches for each, feeds evidence back to the model to produce a corrected draft.

### Step 5 — Final
Low temperature (0.2). Writes the polished final document with clear structure, summary, findings, and sources.

## Output

Saved to `/home/successbrian/research_{slug}_{timestamp}.md`.

## When to Use

- Deep research questions where Brian wants a thorough, multi-angle answer
- Competitive analysis, market research, product evaluations
- Any question where a single LLM call would produce a shallow answer

## When Not to Use

- Quick facts (check local DB/searches instead)
- Current infrastructure state (I should know this)
- Questions where Brian can answer instantly
