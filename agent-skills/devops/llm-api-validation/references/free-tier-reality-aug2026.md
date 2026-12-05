# Free-Tier Reality Check (Aug 18 2026)

Corrects stale free-tier numbers in SKILL.md. Verified live, not from docs.

## Gemini — 20 requests/DAY per model (NOT "~RPM")

Live 429 error body (gemini-3.5-flash, after ~20 requests in one day):

```
quotaMetric: generativelanguage.googleapis.com/generate_content_free_tier_requests
quotaId: GenerateRequestsPerDayPerProjectPerModel-FreeTier
quotaValue: "20"
```

- **20 requests/DAY per project per model.** The earlier "~6-15 RPM / ~10-15 RPM" figures are wrong.
- **Per-model buckets.** When gemini-3.5-flash hit 20/day and started 429ing, gemini-2.5-flash
  and gemini-3.6-flash were both still returning 200 — separate buckets.
- **Rotate across the 3 models ≈ 60 req/day total.** Fine for tens of requests/day, useless for bulk.
- gemini-2.0-flash is deprecated (404 → "use gemini-3.6-flash").

## Groq — llama-3.3-70b is GONE from free; gpt-oss/qwen3.6 are the free workhorses

Pulled from Groq's live docs `freeRows` (columns: model, RPM, RPD, TPM, TPD, ITPM, OTPM):

| Model | RPM | RPD (req/day) | TPM |
|-------|-----|---------------|-----|
| gpt-oss-20b | 30 | **1,000** | 8K |
| gpt-oss-120b | 30 | **1,000** | 8K |
| qwen3.6-27b | 30 | **1,000** | 8K |
| groq/compound | 30 | 250 | 70K |
| llama-prompt-guard-2-* | 30 | 14,400 | 15K (guard models only, not general LLMs) |

- **`meta-llama/llama-3.3-70b` is no longer on the free tier** — moved to paid.
- The old SKILL.md claim "Groq free = 30 RPM, 14,400 RPD (Llama 3.3 70B)" is stale.
- Best free general models for extraction/enrichment: `qwen3.6-27b` (closest drop-in for the
  old local qwen2.5:7b), or `gpt-oss-20b`, both at 1,000 req/day — 50× Gemini's 20/day.

## Kilo gateway (local proxy, Ollama-compatible)

- Listens on `:11436`, routes to `openrouter/free` via api.kilo.ai.
- `model="openrouter/free"` (alias `auto-free`) works; `kilo-auto` is rejected
  ("not a free model"). Used successfully for the data-quality scout.
- RPD/TPM limits of openrouter/free itself not yet measured.

## Token-bucket rule for free tiers

A token bucket that starts FULL bursts up to `capacity` requests instantly on startup, which
can blow a tight daily quota (e.g. Gemini 20/day). Start the bucket EMPTY (`tokens = 0.0`) so
throughput ≤ rpm from t=0; refill at `rpm/60` tokens/sec. Capacity caps post-idle burst.

## GMI Cloud — "free" MiniMax still requires a $50 top-up (Aug 26 2026)

MiniMax Week campaign (2026.08.24 – 2026.09.06): MiniMax M3, M2.7, Speech 2.8, and Music 3.0
are "free for 14 days." BUT GMI Cloud is a prepaid platform — "free" applies to per-token
pricing only, not to access. The dashboard's own onboarding copy says:

> "Make your initial deposit — Top up $50 and get +$3 bonus credit to start using models on GMI Cloud."

So before any API call is served (even to a $0/model), the account must be funded. The official
MiniMax Week FAQ only claims "creating a GMI account is free and the models are free during the
campaign" — it is silent on the deposit requirement. Classic prepaid-cloud gotcha.

- Model IDs (OpenAI-compatible `https://api.gmi-serving.com/v1`): `MiniMaxAI/MiniMax-M3`
  (frontier reasoning, 1M-token ctx, fp8), `MiniMaxAI/MiniMax-M2.7` (fast agents).
  Also Anthropic-compatible via `/v1/messages`.
- H3 (video) is NOT part of the free campaign — standard price, billed per request.
- Alt access path is OpenRouter (also prepaid, same top-up caveat).
- Lesson: "free tier" ≠ "free access" on prepaid inference clouds. Verify account balance /
  initial deposit BEFORE benchmarking or debugging as a model/quota/auth issue.
