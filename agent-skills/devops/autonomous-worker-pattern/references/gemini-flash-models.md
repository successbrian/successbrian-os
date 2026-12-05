# Gemini Flash Models — Tested Aug 10, 2026

## Active Models (Free Tier)

| Model | Burst Limit | Sustained RPM | Quality Rank | Notes |
|-------|------------|---------------|-------------|-------|
| gemini-2.5-flash | 6 requests | ~10 RPM | #2 | Google grounding WORKS. Verbose thinker on code. |
| gemini-3.5-flash | 15 requests | ~10-15 RPM | #3 | Best quota but safety filter blocks creative. 503 under load. |
| gemini-3.6-flash | 7 requests | ~7-10 RPM | #1 | Best quality+ efficiency. Lowest token burn. Primary choice. |

## Quality Comparison (8 Prompts)

Tested: logic puzzle, haiku, code (Manacher's), math reasoning.
- 3.6 Flash: best quality, most efficient, no safety issues
- 2.5 Flash: thinks 2-3x more on code (costs more tokens)
- 3.5 Flash: blocked harmless haiku (safety filter false positive)

## Rate Limits

- Per-model limits. Using one doesn't consume another's quota.
- Combined: ~22-28 RPM rotating all 3 models.
- Window: ~60 second reset after hitting burst limit.

## Google Search Grounding

- 5,000 free searches/month, shared across ALL models.
- Resets 1st of month at midnight Pacific (2am CDT).
- Grounding works on 2.5 Flash free tier. 3.5/3.6 untested (rate-limited during test).
- Regular text generation is UNLIMITED (rate-limited by RPM only).

## API Key

Stored at `/vibecoder/.env` as `GEMINI_API_KEY`.
Test method: `curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash?key=$KEY"`
