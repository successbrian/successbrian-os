# Gemini API — Current State (Aug 10, 2026)

Last verified: 2026-08-10 01:15 CDT by Altair against ai.google.dev

## Active Models (Free Tier)

| Model ID | Description | Free? | Context |
|----------|-------------|-------|---------|
| `gemini-3.6-flash` | Latest frontier Flash — best quality | Free (in/out) | — |
| `gemini-3.5-flash` | Intelligent + fast | Free (in/out) | — |
| `gemini-3.5-flash-lite` | Most cost-efficient GA | Free (in/out) | — |
| `gemini-2.5-flash` | Hybrid reasoning, thinking budgets | Free (in/out) | 1M tokens |
| `gemini-2.5-flash-lite` | Smallest, most cost effective | Free (in/out) | — |
| `gemini-2.5-pro` | State-of-art coding/reasoning | Free (in/out) | 1M tokens |

## Deprecated / Shut Down

| Model | Status |
|-------|--------|
| `gemini-2.0-flash` | SHUT DOWN Jun 1, 2026 |
| `gemini-2.0-flash-lite` | SHUT DOWN Jun 1, 2026 |
| `gemini-1.5-flash` | Long gone — not on pricing page |
| `gemini-1.5-pro` | Long gone — not on pricing page |

## Free Tier Details

- **Input + Output tokens**: Free of charge for all Flash/Pro models
- **Rate limits**: Per-model RPM/TPM/RPD — view actual numbers in AI Studio (not published in docs)
- **Spend-based limit**: N/A for free tier (no billing)
- **Grounding w/ Google Search**: 5,000 free search requests/month shared across all Gemini 3.x models, then $14/1K requests
- **Free tier data**: Used to improve Google's products (Yes)

## Key Validation

```bash
# Test if an API key is valid
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash?key=$GEMINI_API_KEY"
# 200 + model JSON = valid key
# 400 "API_KEY_INVALID" = dead/revoked key
```

## Ecosystem Key Status (Aug 10, 2026)

- Brian provided new key: **VALID** (confirmed 01:15 CDT)
- All 3 Flash models tested and working: 2.5, 3.5, 3.6
- Key stored in: `~/.gemini_api_key` (accessible to all profiles)

## Rate Limit Testing Results (Aug 10, 2026 01:20 CDT)

Tested by firing requests until 429/503 with staggered delays:

| Model | Burst Limit | Limiter | Sustainable RPM |
|-------|------------|---------|-----------------|
| gemini-2.5-flash | 6 requests | 429 (rate limit) | ~10 RPM |
| gemini-3.6-flash | 7 requests | 429 (rate limit) | ~7-10 RPM |
| gemini-3.5-flash | 15 requests | 503 (overloaded) | ~10-15 RPM |

**Key finding:** Limits ARE per-model (3.5 got 15 through AFTER 2.5 and 3.6 exhausted theirs).
**Combined:** ~22-28 RPM across all 3 models in rotation.
**Recommendation:** Use 3.5 Flash first (best quota), fall back to 3.6/2.5 when overloaded.

## Rate Limits Architecture

- **Per-project**, not per-API-key
- **Per-model** — each model has independent RPM/TPM limits
- **RPD** (requests per day) resets at midnight Pacific time
- Using one model does NOT consume another model's quota
- Free tier → Tier 1 requires setting up a billing account

## See Also

- `autonomous-worker-pattern/references/gemini-flash-models.md` — full test results with quality rankings and grounding details
- `autonomous-worker-pattern/references/telegram-coexistence.md` — Telegram delivery without conflicting with OpenClaw
