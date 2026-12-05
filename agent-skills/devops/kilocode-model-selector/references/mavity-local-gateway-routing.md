# Mavity Local Kilo Gateway Routing — Poolside 429 Bypass (Jul 24, 2026)

## Problem
Mavity gateway configured for `poolside/laguna-xs-2.1:free` (and s, m variants). All Poolside Laguna free tier models return HTTP 429 (rate limited) consistently. Mavity gateway unusable for inference.

## Root Cause
Poolside free tier capacity exhausted. All three Laguna models (s, xs, m) share same rate limit bucket. No reliable access.

## Solution: Local Kilo Gateway on :11436 routing `kilo-auto/free`

### Architecture
```
Mavity Hermes Gateway (:8081)
       │
       ▼ kilocode provider, base_url=http://localhost:11436
Kilo Gateway (:11436)
       │
       ├─► kilo-auto/free  (rotates through available free models)
       ├─► nvidia/nemotron-3-super-120b-a12b:free
       ├─► nvidia/nemotron-3-ultra-550b-a55b:free
       └─► (other free models from KiloCode API)
```

### Changes Required (4 Files)

#### 1. Mavity Profile Config (`~/.hermes/profiles/mavity/config.yaml`)
```yaml
model:
  provider: kilocode
  base_url: http://localhost:11436
  default: kilo-auto/free
  api_key: ''
  reasoning: ''
```

#### 2. Kilo Gateway — Model Prefixes (`/home/agents/workspace/scripts/kilo_gateway.py`)
```python
# Line ~45: Add kilo-auto and openrouter to recognized prefixes
KILO_MODEL_PREFIXES = [
    "poolside/", "nvidia/", "kwaipilot/", "inclusionai/",
    "cohere/", "stepfun/", "kilo-auto/", "openrouter/",  # ← ADDED
]
```

#### 3. Kilo Gateway — Chat Completions Endpoint (`/home/agents/workspace/scripts/kilo_gateway.py`)
```python
# Add OpenAI-compatible /chat/completions endpoint (line ~280)
@app.post("/chat/completions")
async def chat_completions(request: ChatCompletionRequest):
    # Transform KiloCode streaming → OpenAI format
    # Required for Hermes kilocode provider compatibility
```

#### 4. Hermes Core — Preserve User-Set base_url (3 Files)

**A. `model_switch.py:963`** — Don't override explicit base_url
```python
# Before: if api_key and base_url:
# After:  if base_url:  # User explicitly set base_url, preserve it
if base_url:
    config['model']['base_url'] = base_url
config['model']['api_key'] = api_key or "no-key-required"
```

**B. `cli.py:3228`** — Track explicit base_url
```python
# Before: _explicit_base_url = base_url if api_key and base_url else None
# After:
_explicit_base_url = base_url if base_url else None
```

**C. `agent_init.py:690`** — Default api_key for local gateway
```python
# Before: if api_key and base_url:
# After:  if base_url:  # Local gateway often needs no key
if base_url:
    config['api_key'] = api_key or "no-key-required"
```

### Systemd Service (`/etc/systemd/system/hermes-gateway-mavity.service`)
```ini
[Unit]
Description=Hermes Gateway: mavity
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=successbrian
Group=successbrian
WorkingDirectory=/home/successbrian/.hermes/profiles/mavity
Environment=HERMES_HOME=/home/successbrian/.hermes/profiles/mavity
Environment=TELEGRAM_BOT_TOKEN=<from main .env>
ExecStart=/home/successbrian/.hermes/hermes-agent/venv/bin/python -m hermes_cli.main gateway run --replace
Restart=always
RestartSec=15
TimeoutStopSec=240

[Install]
WantedBy=multi-user.target
```

### Telegram Token Sync
- Mavity `.env`: `TELEGRAM_BOT_TOKEN=<real token from BotFather>`
- Mavity `auth.json`: `credential_pool.telegram[0].access_token = "env:TELEGRAM_BOT_TOKEN"`

### Verification
```bash
# 1. Gateway running on :8081
systemctl status hermes-gateway-mavity

# 2. Model routing works
curl -X POST http://localhost:8081/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "kilo-auto/free", "messages": [{"role": "user", "content": "ping"}]}'

# 3. Kilo Gateway healthy
curl http://localhost:11436/health
curl http://localhost:11436/api/tags | jq '.models[].name' | grep -E "(nemotron|kilo-auto)"
```

## Result
- Mavity gateway: **RUNNING** on port 8081
- Model: `kilo-auto/free` via local Kilo Gateway :11436
- Poolside 429: **BYPASSED** — never hits Poolside endpoints
- Free model pool: 8+ models rotating (Nemotron Super, Ultra, Kat-Coder, Ling, North, Step, Laguna-s/xs if they recover)

## Fallback Chain (Now Effective)
```
Primary:    kilo-auto/free (via local :11436) → rotates all free models
Fallback:   nemotron-3-super-120b-a12b:free (direct via KiloCode API)
Fallback:   nemotron-3-ultra-550b-a55b:free (direct via KiloCode API)
Last:       deepseek-v4-flash (if DEEPSEEK_FUNDED=true)
```

## Key Insight
**Local Kilo Gateway = Control Plane.** When upstream free tiers fail (Poolside 429, DeepSeek 402), the local gateway's `kilo-auto/free` router absorbs the failure and rotates to working models. Single point of configuration for entire fleet.

## Related
- `kilocode-model-selector` skill — daily model sync, fallback chain
- `ecosystem-orchestration` — fleet model routing policy
- `hermes-profile-management` — profile consolidation, systemd deployment