# Agent Configuration Template — KiloCode Unified Gateway

Use this template to configure any Hermes agent profile to use the unified KiloCode gateway.

## Profile Config (config.yaml)

```yaml
# ~/.hermes/profiles/<agent-name>/config.yaml
model: "{{ kilocode_model }}"  # Resolved at runtime
provider: openai-compatible
base_url: "https://api.kilo.ai/api/gateway"
api_key_env: KILOCODE_API_KEY
temperature: 0.7
max_tokens: 8192
```

## Environment Setup

```bash
# In agent's environment (systemd, profile, or shell)
export KILOCODE_API_KEY="your-key-from-dealdsk-profile"
```

## Runtime Model Resolution

The `{{ kilocode_model }}` placeholder is resolved by reading the shared config at startup:

```python
# In agent startup script or Hermes wrapper
from kilocode_gateway import get_active_model

os.environ['KILOCODE_MODEL'] = get_active_model()
# Then let Hermes read it, or pass --model at CLI
```

## Systemd Service Example

```ini
# /etc/systemd/system/meghan-alpha.service
[Unit]
Description=Meghan Alpha Agent (KiloCode Gateway)
After=network.target

[Service]
Type=simple
User=successbrian
Environment=KILOCODE_API_KEY=***
ExecStart=/home/successbrian/.local/bin/hermes chat --profile meghan-alpha
Restart=on-failure
RestartSec=10

# Read model from shared config at startup
ExecStartPre=/bin/bash -c 'export KILOCODE_MODEL=$(python3 -c "from kilocode_gateway import get_active_model; print(get_active_model())")'
```

## Hermes CLI Usage

```bash
# Use current active model
hermes chat --model $(python3 -c "from kilocode_gateway import get_active_model; print(get_active_model())")

# Or use /model command interactively:
/model list
/model use deepseek-pro
/model use nemotron-ultra-free
```

## Fallback Logic (automatic)

The gateway config implements:

```
if deepseek_funded:
    model = deepseek/deepseek-v4-pro
else:
    model = fallback_model  # nemotron-3-ultra-free
    # OR use auto-free router: kilo-auto/free
```

Agents always get the correct model by calling `get_active_model()`.

## Updating Model Without Restart

Some agents can hot-reload config. For Hermes, use:

```bash
# In agent's terminal/session:
/model use nemotron-ultra-free
# Or programmatically:
python3 -c "
import json
config = json.load(open('/home/agents/workspace/config/kilocode-gateway.json'))
config['model_aliases']['current'] = 'nvidia/nemotron-3-ultra-550b-a55b:free'
json.dump(config, open('/home/agents/workspace/config/kilocode-gateway.json', 'w'), indent=2)
"
```

## Available Free Models (as of 2026-07-23)

| Alias | Model ID | Best For |
|-------|----------|----------|
| `nemotron-ultra-free` | `nvidia/nemotron-3-ultra-550b-a55b:free` | **General reasoning, orchestration** (1M context) |
| `kilo-auto-free` | `kilo-auto/free` | Auto-rotate through free models |
| `nemotron-super-free` | `nvidia/nemotron-3-super-120b-a12b:free` | Efficient MoE, 262K context |
| `ling-flash-free` | `inclusionai/ling-3.0-flash:free` | Agentic, 5.1B active params |
| `step-flash-free` | `stepfun/step-3.7-flash:free` | Multimodal, 262K context |
| `kat-coder-free` | `kwaipilot/kat-coder-pro-v2.5:free` | **Coding agents** |
| `north-mini-code-free` | `cohere/north-mini-code:free` | Sparse MoE coding |

## Cron Integration

The daily sync runs at **5:00 AM CT**:

```
Job: KiloCode Gateway Model Sync (5am CT daily)
ID: f74741c4d236
Script: kilocode-model-sync.py
Output: /home/agents/workspace/config/kilocode-gateway.json
```

All agents pick up changes on next model resolution or `/model` command.

## Monitoring

Check gateway status:

```bash
# Via script
python3 /home/successbrian/.hermes/scripts/model-selector.py status

# Via alias
/model status

# Check sync state
cat /home/agents/workspace/config/kilocode-gateway-state.json
```

## DeepSeek Funding Toggle

Set `DEEPSEEK_FUNDED=false` env var or update config to disable primary:

```bash
# In cron or manually
DEEPSEEK_FUNDED=false python3 /home/successbrian/.hermes/scripts/kilocode-model-sync.py
```

Or edit config directly:

```bash
python3 -c "
import json
c = json.load(open('/home/agents/workspace/config/kilocode-gateway.json'))
c['deepseek_funded'] = False
json.dump(c, open('/home/agents/workspace/config/kilocode-gateway.json', 'w'), indent=2)
"
```