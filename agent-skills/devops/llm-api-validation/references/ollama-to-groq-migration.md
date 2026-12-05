# Migrating a Worker off Local Ollama → Groq Free Tier

Recipe for repointing a local `qwen2.5:7b` worker at Groq free tier. Done 3× on Alpha
Aug 2026 (gemini_enrichment_worker, deep_research_loop, searxng_name_resolver). Local
qwen2.5:7b on a CPU-only box crawls at ~0.5 tok/s and oversubscribes the host; Groq gives
1,000 req/day free at ~300 tok/s.

## The swap (5 steps)

1. **URL** — Ollama native generate → Groq OpenAI-compatible chat:
   `http://localhost:11434/api/generate` → `https://api.groq.com/openai/v1/chat/completions`

2. **Request shape** — `{"model","prompt","stream"}` → `{"model","messages":[{"role":"user","content":...}],"temperature","max_tokens"}`.
   Headers: `Authorization: Bearer $GROQ_API_KEY`, `Content-Type: application/json`.

3. **Response parse** — `r.json()["response"]` → `r.json()["choices"][0]["message"]["content"]`.

4. **Token bucket** — Groq free = 30 RPM / 1,000 RPD. Start EMPTY (`tokens = 0.0`) so no
   startup burst; serialize with a lock if the worker is threaded (ThreadPoolExecutor).

5. **Strip `<think>`** if the model is Qwen3-family (a reasoning model):
   ```python
   def _strip_think(text):
       if "</think>" in text:
           text = text.split("</think>", 1)[1]
       return text.strip()
   ```
   Without it, `text.find('{')` grabs a `{` inside the reasoning text and `json.loads` fails
   with "Expecting property name enclosed in double quotes" (line 1 column 2).

## Verified facts (Aug 2026)

- Groq free model IDs are NAMESPACED: `qwen/qwen3.6-27b`, `openai/gpt-oss-20b`,
  `openai/gpt-oss-120b`, `groq/compound`. Use the full prefix — bare `qwen3.6-27b` 404s.
- Discover live: `curl -s https://api.groq.com/openai/v1/models -H "Authorization: Bearer $GROQ_API_KEY"`.
- Gemini free is 20 req/day PER MODEL (rotate 3 models for ~60/day); Groq's 1,000/day dwarfs it —
  prefer Groq for bulk extraction, Gemini only for tens-of-requests workloads.

## Kilo gateway alternative

`kilo_gateway.py` (port 11436) is an Ollama-compatible proxy to `openrouter/free`. It accepts the
SAME `/api/generate` shape as Ollama, so it is a zero-code-change drop-in (just change host to
`:11436` + model to `openrouter/free`). But its free-tier limits are unmeasured and it is a local
proxy hop. Use Groq for a real pipeline; Kilo when you need zero code changes and can accept
unknown limits.
