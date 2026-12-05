# Kilo Gateway Anatomy (kilo_gateway.py, :11436)

Source: `/home/agents/workspace/scripts/kilo_gateway.py` (python3, runs detached — PID varies,
parented to PID 1). Listens on `0.0.0.0:11436`. Drop-in proxy that routes free-model calls to
the Kilo/OpenRouter free tier and everything else to real Ollama (`:11434`).

## Endpoint → response format (verified from source, Aug 24 2026)

The gateway parses/returns DIFFERENT formats per endpoint — this is why AnythingLLM (Ollama
client) breaks on it:

| Endpoint | Request parsed as | Response format |
|----------|-------------------|-----------------|
| `/api/generate` | Ollama (`prompt`, `model`, `options.timeout`) | Ollama (`{"response": "...", "done": true, "model": ...}`) |
| `/api/chat` | OpenAI (`messages`) | **OpenAI** (`choices[0].message.content`) |
| `/v1/chat/completions` | OpenAI (`messages`) | OpenAI |
| `/chat/completions` | OpenAI (`messages`) | OpenAI |

GET on any endpoint → `501 Unsupported method` (POST-only; not a real Ollama, so
`curl :11436/api/tags` or `/api/version` returns HTML 501 — that is NORMAL).

## Model routing

`KILO_MODEL_PREFIXES = ("qwen3.6", "poolside", "kilo-auto", "openrouter", "nvidia")`.
Any requested model whose name starts with one of these prefixes → routed to the Kilo API.
Every other model → proxied to real Ollama (`OLLAMA_FALLBACK_URL`, default
`http://localhost:11434`) via `/api/generate`.

This is why `nvidia/nemotron-3-ultra-550b-a55b:free` works through the gateway: the `nvidia`
prefix sends it to Kilo, not local Ollama (which does NOT have that model — local Ollama only
has e.g. `qwen2.5:*`, `nemotron-3-super:cloud`, `nemotron-3-nano:latest`).

## Env / config

- `KILO_API_KEY` (or `KILOCODE_API_KEY`) — upstream auth; falls back to empty Bearer if unset.
- `KILO_BASE_URL` — default `https://api.kilo.ai/api/gateway/v1/chat/completions`.
- `OLLAMA_FALLBACK_URL` — real Ollama for non-Kilo models.
- `KILO_GATEWAY_PORT` — default `11436`.
- Allowlist read from `/home/agents/workspace/config/kilocode-gateway.json` (`free_models` /
  `paid_models`). Paid models are rejected (`error` field) if only free models are allowed.

## Why AnythingLLM chat 500s through it

AnythingLLM's Ollama client POSTs `/api/chat` and expects an Ollama-format `message` object
(or SSE `data:` chunks when streaming). The gateway returns a full OpenAI-format
`chat.completion` instead (and ignores `stream:true`), so AnythingLLM's parser reads
`response.message.content` from `undefined` →

```
Ollama::getChatCompletion failed to communicate with Ollama. Cannot read properties of
undefined (reading 'content')
```

→ HTTP 500 surfaced to the querying agent (Meghan). See parent SKILL.md "Chat HTTP 500" section
and `references/chat-500-sse-mismatch.md` for the probe recipe and the fix options (leave /
switch provider / make the gateway emit true Ollama `message` format for `/api/chat`).
