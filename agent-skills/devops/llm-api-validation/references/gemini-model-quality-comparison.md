# Gemini Flash Model Quality Comparison — Aug 2026

**Test date:** August 10, 2026  
**Methodology:** Same 4 prompts across all 3 models, with Google Search grounding where noted. Timed with thinking token tracking.

## Models Tested

- `gemini-2.5-flash` — "hybrid reasoning, 1M context, thinking budgets"
- `gemini-3.5-flash` — "most intelligent model built for speed"
- `gemini-3.6-flash` — "latest frontier Flash — best quality"

## Prompt 1: Logic Puzzle (Bat & Ball)

**Prompt:** "A bat and a ball cost $1.10 in total. The bat costs $1.00 more than the ball. How much does the ball cost?"

**Correct answer: $0.05** (classic cognitive reflection test — most humans say $0.10)

| Model | Answer | Thought | Output | Total | Verdict |
|-------|--------|---------|--------|-------|---------|
| 2.5 Flash | ✅ $0.05 | 329 | 290 | 653 | Correct, verbose algebra |
| 3.5 Flash | ✅ $0.05 | 350 | 95 | 479 | Correct, concise |
| 3.6 Flash | ✅ $0.05 | 590 | 83 | 707 | Correct, most thinking |

**Winner:** All three got it right. 3.5 most concise.

## Prompt 2: Creative Haiku

**Prompt:** "Write a haiku about a sysadmin who hasn't slept in 3 days."

| Model | Result | Thought | Output | Verdict |
|-------|--------|---------|--------|---------|
| 2.5 Flash | "Eyes red, coffee's cold / The terminal's glowing screen / Sleep, a forgotten dream" | 987 | 23 | 🥉 Poetic, generic |
| 3.5 Flash | **BLOCKED** (NO TEXT) | 0 | 0 | 🔴 Safety filter triggered |
| 3.6 Flash | "Three days without sleep / Glowing screens and burning eyes / Please, just let it boot" | 791 | 20 | 🥇 Funny, relatable |

**Winner:** 3.6 Flash — best haiku, natural humor. 3.5 Flash **FAILED** — safety filter on "hasn't slept in 3 days" phrase. This is a significant risk for any creative or human-content tasks.

## Prompt 3: Code (Manacher's Algorithm)

**Prompt:** "Write a Python function that finds the longest palindromic substring in O(n) time."

| Model | Thought | Output | Total | Notes |
|-------|---------|--------|-------|-------|
| 2.5 Flash | 4,530 | 1,788 | 6,337 | 🔥 Massive thinking. Most thorough explanation with string transformation walkthrough. |
| 3.5 Flash | 2,126 | 1,079 | 3,224 | Solid implementation, good explanation |
| 3.6 Flash | 1,845 | 924 | 2,788 | 🏆 Most efficient, still correct |

**Winner:** 3.6 Flash — correct algorithm with 56% fewer tokens than 2.5 Flash. 2.5 over-explains.

## Prompt 4: Multi-Step Reasoning (API Rotation)

**Prompt:** "If I have 3 API keys each with 10 RPM, and I rotate them round-robin with a 2-second delay between requests, what is my maximum sustainable throughput? Explain step by step."

| Model | Thought | Output | Total | Answer |
|-------|---------|--------|-------|--------|
| 2.5 Flash | 1,192 | 725 | 1,960 | 30 RPM ✅ |
| 3.5 Flash | 2,555 | 737 | 3,335 | 30 RPM ✅ |
| 3.6 Flash | 1,122 | 815 | 1,980 | 30 RPM ✅ |

**Winner:** All correct (30 RPM). 3.5 thinks 2x more than the others. 3.6 most efficient.

## Google Search Grounding Test

Tested with `tools: [{'google_search': {}}]` on dork-style, YouTube, and news queries. Results pending at time of quality test — see `references/gemini-current-state.md` for final grounding results.

## Overall Rankings

| Rank | Model | Strengths | Weaknesses |
|------|-------|-----------|------------|
| 🥇 | **gemini-3.6-flash** | Most efficient, best creative output, correct logic, no safety false positives | Lower burst quota (7 req) |
| 🥈 | **gemini-2.5-flash** | Most thorough explanations, good creative, 1M context | Massive token overhead on code (2-3x others), lowest burst (6 req) |
| 🥉 | **gemini-3.5-flash** | Best quota (15+ burst), concise on simple tasks | Safety filter blocks innocuous content, 503 overload risk, inconsistent |

## Production Recommendation

```
Primary:   gemini-3.6-flash  (best all-rounder)
Fallback:  gemini-2.5-flash  (when 3.6 quota exhausted)
Special:   gemini-3.5-flash  (non-creative tasks only — safety filter risk)
```

**Thinking token note:** 65-80% of all tokens on reasoning tasks are thinking tokens. This is free on the free tier but counts against TPM limits. For budget-sensitive workloads, 3.6 Flash gives best quality-per-token ratio.

## Prompt Engineering Notes

- 3.5 Flash's safety filter may trigger on: sleep deprivation references, medical terminology, any phrase suggesting human vulnerability. Avoid creative/poetic prompts on 3.5.
- 2.5 Flash needs explicit "be concise" instructions to avoid token bloat on code tasks.
- All models respond well to structured prompts (numbered questions, explicit "step by step" requests).
