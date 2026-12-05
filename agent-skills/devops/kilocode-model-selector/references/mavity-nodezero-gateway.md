# Mavity on Node Zero — Kilo Code Remote Provider (Aug 2026)

## Context

Mavity on Node Zero (100.118.196.66) is a **custom Flask app** (`/opt/mavity/mavity_app.py`), NOT a standard Hermes gateway. It has its own `process_telegram_command` method and 3-tier model routing (DeepSeek → Kilo → Ollama).

LiteLLM was removed from Node Zero in Aug 2026. Mavity now uses the remote Kilo Code provider (`https://api.kilo.ai/api/gateway`) instead of a local gateway.

## Key Distinction: Kilo Code Is a Remote Provider

**Kilo Code is NOT a local proxy.** It is a remote LLM model provider at `https://api.kilo.ai/api/gateway`. The local port 11436 is an Ollama-compatible proxy for local model serving — it is NOT the Kilo Code provider.

When configuring Mavity (or any Hermes profile) to use Kilo Code, use the remote endpoint:
- `base_url: https://api.kilo.ai/api/gateway` (in config.yaml)
- `KILO_GATEWAY_URL=https://api.kilo.ai/api/gateway` (in systemd service)

Do NOT use `http://localhost:11436` or `http://100.118.196.66:4000` as the Kilo Code endpoint.

## Mavity Configuration

### 1. Set KILO_GATEWAY_URL to remote Kilo Code API

```ini
# /etc/systemd/system/mavity.service
Environment=KILO_GATEWAY_URL=https://api.kilo.ai/api/gateway
Environment=KILO_API_KEY=<real-API-key-from-altair-.env>
```

### 2. Add `/model` command handler in `process_telegram_command()`

Add after the `/health` handler (before `/a2a`):

```python
if text == "/model":
    try:
        r = requests.get("https://api.kilo.ai/api/gateway/models", timeout=5)
        if r.ok:
            models = r.json().get("data", [])
            msg = "Available models:\n"
            for m in models[:10]:
                mid = m.get("id", m.get("name", "unknown"))
                msg += "  - " + mid + "\n"
            if len(models) > 10:
                msg += "  ... and " + str(len(models)-10) + " more\n"
            return msg
    except Exception:
        pass
    return "Available models:\n  - deepseek-chat (primary)\n  - kilo-auto/free (Kilo Code)\n  - openrouter/free (fallback)"
```

### 3. Set KILO_API_KEY in systemd service

The real API key (not dummy) is required for Mavity to use the Kilo Code provider. Get it from the altair profile's `.env` at `~/.hermes/profiles/altair/.env` (`KILOCODE_API_KEY`).

## SSH Access to Node Zero

- User: `root` (Brian's preferred SSH user for Node Zero)
- Format: `ssh root@100.118.196.66`
- Key-based auth via ed25519 key
- Port: 22 (standard)
- If SSH fails, check: `ss -tlnp | grep 22` and `cat /etc/ssh/sshd_config | grep AuthorizedKeysFile`

## LiteLLM Removal (Aug 2026)

LiteLLM was removed from Node Zero — no longer used. If any code references litellm, it needs to be updated to use the Kilo Code provider directly or another provider. Check for litellm references in:
- `/etc/systemd/system/litellm.service` (deleted)
- `/etc/litellm/config.yaml` (deleted)
- Any Python scripts importing litellm

## Key Differences from Standard Hermes Gateway Setup

| Aspect | Standard Hermes Gateway | Mavity on Node Zero |
|--------|------------------------|---------------------|
| Architecture | Hermes CLI gateway | Custom Flask app |
| Config file | `~/.hermes/config.yaml` | `/opt/mavity/mavity_app.py` |
| Model routing | Hermes provider config | Hardcoded in `_call_ai()` |
| `/model` command | Hermes built-in | Custom handler in `process_telegram_command()` |
| Provider | kilocode (remote) | kilocode (remote) |
| API endpoint | `https://api.kilo.ai/api/gateway` | `https://api.kilo.ai/api/gateway` |
| Auth | OAuth/API key | API key (KILO_API_KEY) |