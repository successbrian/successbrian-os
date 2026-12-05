# Gemini Flash Models — Free Tier (Aug 10, 2026)

## Available Models

| Model ID | Description | Context | Grounding |
|----------|-------------|---------|-----------|
| `gemini-3.6-flash` | Latest frontier Flash — best quality | — | Untested (quota exhausted during test) |
| `gemini-3.5-flash` | Intelligent + fast | — | Untested (quota exhausted) |
| `gemini-2.5-flash` | Hybrid reasoning, thinking budgets | 1M tokens | ✅ WORKS on free tier |

## Rate Limits (per model, free tier)

| Model | Burst Limit | Sustainable RPM |
|-------|------------|-----------------|
| gemini-2.5-flash | 6 requests | ~10 RPM |
| gemini-3.6-flash | 7 requests | ~7-10 RPM |
| gemini-3.5-flash | 15 requests | ~10-15 RPM |

Limits are PER-MODEL (not shared). Combined: ~25 RPM rotating all 3.
RPM limits reset daily at midnight Pacific (2am CDT).

## Quality Benchmarks (tested Aug 10, 2026 02:00 CDT)

Tested across 4 prompt types: logic (bat/ball), creative (haiku), coding (Manacher's), reasoning (API throughput).

**Winner: gemini-3.6-flash** — best quality/efficiency ratio, no safety false positives.

| Model | Bat/Ball | Haiku | Code | Reasoning | Verdict |
|-------|----------|-------|------|-----------|---------|
| 2.5 Flash | ✅ $0.05 | 🥉 decent | 6,337 tok (verbose) | ✅ | Overthinks code |
| 3.5 Flash | ✅ $0.05 | 🔴 BLOCKED | 3,224 tok | ✅ 30 RPM | Safety filter blocks creative |
| 3.6 Flash | ✅ | 🥇 best haiku | 2,788 tok (efficient) | ✅ 30 RPM | Best all-rounder |

## Thinking Token Overhead

65-80% of total tokens are thought tokens on reasoning/code tasks.
On free tier this doesn't cost money but counts against TPM rate limits.

Example: "longest palindrome O(n)" — 2.5 Flash used 4,530 thought tokens vs 1,788 output (72% overhead).

## Google Search Grounding

- Available on free tier: 5,000 searches/month (shared across all models)
- Resets 1st of each month at midnight Pacific (2am CDT)
- After 5,000: $14/1,000 requests (paid tier)
- Verified working on 2.5 Flash (returned real YouTube results: Tushar Roy video, 407K views)
- 3.5 and 3.6 grounding status: untested (quota exhausted)

## Recommendation

**Primary:** gemini-3.6-flash (best quality, efficient)
**Fallback:** gemini-2.5-flash (grounding works, thorough)
**Avoid for creative:** gemini-3.5-flash (safety filter false positives)

For web-grounded searches: use gemini-2.5-flash exclusively (only model confirmed to support grounding on free tier).

## API Key

Stored at `/vibecoder/.env` as `GEMINI_API_KEY`.
