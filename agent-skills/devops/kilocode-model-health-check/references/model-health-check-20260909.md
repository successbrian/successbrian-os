# KiloCode live catalog verification — 2026-09-09

## Snapshot
- Catalog GET: `https://kilo.ai/api/gateway/models`
- Observation: `2026-09-09T15:03:56Z`
- HTTP Date: `Wed, 09 Sep 2026 15:03:56 GMT`
- Catalog total: 369
- `isFree: true`: 19
- Literal `:free`: 17
- Free routers/other: 2 (`kilo-auto/free`, `openrouter/free`)
- Free Gemini entries: 0

## Minimax result
Neither `minimax/minimax-m3:free` nor `minimax/minimax-m2.7:free` exists in the full catalog. Direct chat probes returned HTTP 404 with `error_type: model_not_found`. The paid base IDs `minimax/minimax-m3` and `minimax/minimax-m2.7` still exist with `isFree: false` and nonzero pricing.

## First-sweep live categories
A no-key PING probe of all 19 free text/chat entries produced:
- OK with final content: 6
- HTTP 200 reasoning-only/no final content: 8
- HTTP 429 rate-limited: 4
- HTTP 200 envelope containing upstream 502: 1

Retry evidence:
- `nvidia/nemotron-3-ultra-550b-a55b:free`: one OK, then embedded upstream 502 — intermittent overload.
- `poolside/laguna-s-2.1:free`: one OK, then 429 — intermittent/provider-account limit.
- `poolside/laguna-xs-2.1:free`: repeated 429 from OpenRouter shared pool.
- `thinkingmachines/inkling:free` and `thinkingmachines/inkling-small:free`: repeated 429 with daily shared-capacity limit and zero remaining.

## Durable interpretation rules
- Catalog absence + exact-ID 404 = removed/unavailable exact model.
- HTTP 429 = capacity/account state, not removal.
- HTTP 200 is not automatically healthy: inspect final `content`; reasoning-only and embedded errors are degraded.
- Keep first-sweep and retry results separate so transient recovery is visible without hiding instability.
