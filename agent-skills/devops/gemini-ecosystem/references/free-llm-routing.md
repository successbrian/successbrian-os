# Free-tier LLM routing landscape (verified Aug 2026)

Which free LLM to use for which workload, with exact model IDs and quirks.
Model IDs must include the vendor prefix on Groq and Kilo — the #1 cause of "model not found".

## Groq (free tier: 30 RPM / 1,000 req/day per model)

OpenAI-compatible chat-completions API (NOT Ollama format). Exact IDs:

- `qwen/qwen3.6-27b` — best drop-in for the old local qwen2.5:7b (extraction)
- `openai/gpt-oss-20b`, `openai/gpt-oss-120b`
- `groq/compound` (250/day)
- llama-3.3-70b is NO LONGER on the free tier.

Response shape: `choices[0].message.content`. Auth: `Authorization: Bearer $GROQ_API_KEY`.

## Groq + Qwen3.6: strip the <think> block

`qwen/qwen3.6-27b` is a reasoning model and emits a `<think>...</think>` block BEFORE the
real answer. This breaks naive `response.find('{')` JSON extraction. Strip it first:

```python
if "</think>" in text:
    text = text.split("</think>", 1)[1]
```

## Kilo gateway (local :11436, Ollama-compatible)

`POST /api/generate` proxy to the Kilo API. Routing is controlled by
`KILO_MODEL_PREFIXES` in `kilo_gateway.py` — only those prefixes route to Kilo; everything
else falls through to local Ollama (and fails if not a local model). Free models are listed
in `config/kilocode-gateway.json` → `free_models`.

Free models that WORK (clean `content`):
- `nvidia/nemotron-3-ultra-550b-a55b:free` — 550B, the best free "CEO brain"/deep-reasoning
- `nvidia/nemotron-3-super-120b-a12b:free` — 120B
- `kilo-auto/free`, `openrouter/free` — auto-routers (no prefix change needed to route)

Free models that are BROKEN (empty `content`, output trapped in `reasoning`):
- `stepfun/step-3.7-flash:free` — degenerates into a "wait… wait…" reasoning loop
- `poolside/laguna-s-2.1:free` — errors out

Adding a new provider prefix (e.g. `nvidia`) requires editing `KILO_MODEL_PREFIXES` and
restarting the gateway (now a systemd unit: `kilo-gateway.service`).

## Gemini (free tier: ~20 req/DAY per model — see main SKILL.md)

Not for bulk. Rotate gemini-2.5/3.5/3.6-flash for ~60/day total.
