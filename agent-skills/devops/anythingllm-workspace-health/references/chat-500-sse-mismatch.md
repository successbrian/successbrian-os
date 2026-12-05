# Chat HTTP 500 — Stream/SSE Mismatch (Aug 21 2026)

## Symptom

Agents (e.g. Meghan) log `AnythingLLM query failed: HTTP Error 500` every cycle while
AnythingLLM returns HTTP 200 on `/api/ping` and the gateway answers direct POSTs fine.

## Root cause (narrowed Aug 21)

The Kilo gateway at `:11436` (python3 process) **ignores `"stream": true`** and returns a
full JSON `chat.completion` object instead of SSE `data:` chunks (~15s latency). AnythingLLM's
Ollama client requests streaming by default and expects SSE; a plain JSON body breaks its parser:

```
Ollama::getChatCompletion failed to communicate with Ollama. Cannot read properties of
undefined (reading 'content')
```

AnythingLLM surfaces this as HTTP 500 to the querying agent. This is DISTINCT from the Aug 20
finding (NVIDIA free-tier saturation → upstream 502): the 500 can persist even when upstream is
healthy, because the failure is the gateway's non-SSE response shape, not the upstream model.

## Probe (distinguish the two causes)

```bash
# 1) non-stream — if this returns a completion, upstream is UP
curl -s -m 20 -X POST http://localhost:11436/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"nvidia/nemotron-3-ultra-550b-a55b:free","messages":[{"role":"user","content":"say ok"}],"max_tokens":10}'

# 2) stream=true — if BOTH return full JSON with NO "data:" lines, the 500 is the SSE mismatch
curl -s -m 40 -X POST http://localhost:11436/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"nvidia/nemotron-3-ultra-550b-a55b:free","messages":[{"role":"user","content":"say ok"}],"max_tokens":10,"stream":true}'
```

Interpretation:
- `{"error": "...Upstream error from Nvidia: Service temporarily overloaded", 'code': 502}` → upstream saturation, transient, nothing to fix locally.
- Valid JSON completion on BOTH probes (no SSE lines on stream) → SSE mismatch; gateway ignores stream flag.

## Impact & decision

Meghan degrades gracefully — her query returns `""` and she keeps writing intel via KiloCode
direct (1,299 intel rows/24h observed). So the fix is a Brian decision, not a silent config
change: (1) leave as-is, (2) point AnythingLLM chat at a different provider/model, (3) fix the
gateway to emit SSE. Paid fallbacks change the fleet's DeepSeek burn — ask before switching.

## Meghan key gotcha (don't "fix" it)

Meghan's AnythingLLM key is VALID. Live unit `/etc/systemd/system/meghan-alpha-kilocode.service`
uses `MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ` (SQLite `api_keys` id 5, `meghan-alpha-ceo`).
`/home/successbrian/meghan-alpha-kilocode.service` is a STALE TEMPLATE with the old
`brx-f0e8...` key — editing it does nothing; always grep the /etc unit for Meghan's real env.
