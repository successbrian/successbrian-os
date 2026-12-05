# chatModel ↔ OLLAMA_BASE_PATH mismatch — both directions (Aug 25 2026)

A workspace's `chatModel` must name a model that exists at whatever `OLLAMA_BASE_PATH`
(server/.env) points to. The same symptom (chat HTTP 500) has two mirror-image causes;
the .env base path is the deciding factor.

## Direction A — base path = :11436 (Kilo gateway), chatModel = remote name → CORRECT

`chatModel: "nvidia/nemotron-3-ultra-550b-a55b:free"` with `OLLAMA_BASE_PATH=http://localhost:11436`
is intentional. Do NOT "fix" it to a local model — the gateway only knows remote names.
500s here are upstream saturation or the SSE mismatch (see chat-500-sse-mismatch.md). Brian decision.

## Direction B — base path = :11434 (local Ollama), chatModel = remote name → BROKEN (verified Aug 25)

After .env is reverted to local Ollama (`OLLAMA_BASE_PATH='http://localhost:11434'`,
`OLLAMA_MODEL_PREF='penny:latest'`), any workspace still pinning the remote name 500s every cycle.
Real case: workspace 12 `infrastructure-nodes` (Meghan's memory backend), error:

```
Ollama::getChatCompletion failed to communicate with Ollama. model 'nvidia/nemotron-3-ultra-550b-a55b:free' ...
```

Note the signature: **the model NAME appears in the error** = model-not-found at the endpoint
(distinct from the SSE mismatch error, which has no model name).

### Fix (verified working)

```bash
# 1) Confirm base path direction
grep -nE 'OLLAMA_BASE_PATH|OLLAMA_MODEL_PREF' /home/successbrian/anything-llm/server/.env

# 2) List models that can actually load
curl -s http://127.0.0.1:11434/api/tags

# 3) Flip the workspace chatModel via v1 update endpoint (POST, Bearer key)
curl -s -X POST http://127.0.0.1:3001/api/v1/workspace/<slug>/update \
  -H 'Content-Type: application/json' -H 'Authorization: Bearer <valid-key>' \
  -d '{"chatModel":"qwen2.5:1.5b"}'
```

Under high system load prefer small models (1.5b–7b): large models (24GB nemotron-3-nano)
take minutes to load and every chat times out meanwhile.

## Error-signature disambiguation

| Signature | Meaning | Action |
|---|---|---|
| `failed to communicate with Ollama. model '<name>'` | chatModel absent at OLLAMA_BASE_PATH endpoint | grep .env; flip chatModel to a model that exists there |
| `Cannot read properties of undefined (reading 'content')` | SSE mismatch (gateway returns JSON not SSE) | chat-500-sse-mismatch.md; Brian decision |
| Gateway probe → upstream 502 | NVIDIA free-tier saturation | transient; Meghan degrades gracefully |
| Chat timeout AND direct Ollama timeout | system load crisis, not AnyLLM config | Ollama RAM emergency below |

## Endpoint facts (verified Aug 25)

- `/api/ping` (non-v1) → `{"online":true}`, no auth. Use as health probe.
- `/api/v1/ping` does NOT exist — returns the HTML SPA. Never use as a probe.
- `/api/v1/workspaces`, `/api/v1/workspace/:slug/update`, `/api/v1/workspace/:slug/chat` → JSON, require Bearer key.
- Script-default keys hardcoded in agent scripts (e.g. `brx-f0e8...` in meghan_alpha_kilocode.py) may be
  STALE. The real key is in the live unit env: `systemctl show meghan-alpha-kilocode.service -p Environment`
  (Aug 25: `MR0NA43-5B5M2GD-HEQFHCP-D2J4CFZ`).

## Ollama RAM emergency (load crisis playbook)

When load >> core count, swap is deep, and even 1.5B models time out, it's RAM thrash from resident
models, not an Ollama bug:

```bash
# Resident models + RAM each
curl -s http://127.0.0.1:11434/api/ps   # name, size (bytes), expires_at

# Unload a model gracefully (frees RAM within seconds)
curl -s -m 10 -X POST http://127.0.0.1:11434/api/chat \
  -H 'Content-Type: application/json' -d '{"model":"<name>","keep_alive":0}'

# Stuck llama-server (model loading forever, 500% CPU): owned by 'ollama' user
sudo kill -9 <pid>    # plain kill and sudo kill were ignored; -9 worked
```

Aug 25: 6 resident models ≈ 77GB RAM, load 41/16 cores, swap 88GB. Unloading nemotron-3-nano
freed 23.6GB. Unloading is safe — models reload on demand (slowly under load), so ask Brian
before unloading models other agents may use.
