# Kilo Code Gateway Setup — Node Zero

## Context
Mavity (Hermes agent on Node Zero) needs access to the Kilo Code model gateway. The free Gemini 2.5 Flash tier via LiteLLM was quota-exhausted and has been removed. The local Kilo Code gateway now serves as the model provider.

## Two Gateway Modes

### Mode 1: Mavity (port 4000)
- Unsecured local gateway for Mavity's `/model` Telegram command
- No auth required for local access
- Used with dummy `KILO_API_KEY` in systemd service

### Mode 2: Ollama-Compatible Proxy (port 11436)
- Ollama-compatible API proxy for enrichment specialist and other agents
- Routes to `openrouter/free` via Kilo API
- Requires `KILOCODE_API_KEY` in `.env` or environment
- Used by enrichment-specialist profile at `~/.hermes/profiles/enrichment-specialist/`

## Setup Steps

### 1. Start Kilo Code Gateway on Node Zero
```bash
# As aiprofits user on Node Zero
kilo serve --hostname 0.0.0.0 --port 11436
```

The gateway runs on `http://100.118.196.66:11436`. It's an Ollama-compatible proxy.

### 2. Configure Mavity to Use Local Gateway (port 4000)
In Mavity's `mavity_app.py`, update the `_call_ai` function's Tier 2 URL:
- **Before:** `https://api.kilo.ai/api/gateway/v1/chat/completions` (cloud API, quota-exhausted)
- **After:** `http://100.118.196.66:4000/v1/chat/completions` (local gateway)

### 3. Add `/model` Command Handler to Mavity
Mavity's `process_telegram_command` doesn't have a `/model` handler by default. Add it:

```python
if text == "/model":
    try:
        r = requests.get("http://100.118.196.66:4000/v1/models", timeout=5)
        if r.ok:
            models = r.json().get("data", [])
            msg = "Available models:\n"
            for m in models[:10]:
                mid = m.get("id", m.get("name", "unknown"))
                msg += f"  - {mid}\n"
            return msg
    except Exception:
        pass
    return "Available models:\n  - deepseek-chat (primary)\n  - openrouter/free (local gateway)\n  - llava-phi3 (local Ollama)"
```

### 4. Set KILO_API_KEY (Dummy Value) for Mavity
Mavity's `_call_ai` checks `if KILO_API_KEY:` before using Tier 2. Set a dummy value so the local gateway is used:
```ini
# /etc/systemd/system/mavity.service
Environment=KILO_API_KEY=dummy-...
```

### 5. Configure Enrichment Specialist (port 11436)
The enrichment-specialist Hermes profile uses the Ollama-compatible proxy:

```yaml
# ~/.hermes/profiles/enrichment-specialist/config.yaml
kilo_gateway:
  enabled: true
  port: 11436
  url: http://100.118.196.66:11436
  model_prefix: openrouter/free
  api_key_env: KILOCODE_API_KEY
```

```env
# ~/.hermes/profiles/enrichment-specialist/.env
KILO_GATEWAY_URL=http://100.118.196.66:11436
KILOCODE_API_KEY=<from altair profile .env>
DEFAULT_MODEL=openrouter/free
FALLBACK_MODEL=deepseek-chat
```

### 6. Restart Services
```bash
systemctl daemon-reload
systemctl restart mavity
# n8n restart not needed for gateway changes
```

## Verification
- `curl http://localhost:11436/api/generate -X POST -d '{"model":"openrouter/free","prompt":"test"}'` — should return valid response
- `curl http://localhost:4000/` — Mavity gateway (may not expose endpoints)
- `systemctl status mavity` — should show active
- Test `/model` command in Mavity's Telegram chat

## Notes
- The local Kilo Code gateway doesn't expose an OpenAI-compatible `/v1/models` endpoint in all versions. The fallback in the `/model` handler lists known models manually.
- The gateway is unsecured — only use on trusted internal networks.
- The Ollama-compatible proxy (port 11436) is the preferred gateway for agent LLM access.
- If Mavity's `/model` still doesn't work, check that the `requests` library is available in Mavity's Python environment.