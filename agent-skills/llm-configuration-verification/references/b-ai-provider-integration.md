# b.ai Provider Integration — Reference

**Session**: 2026-09-14 | Added b.ai as 10th free provider in Hermes fallback chain

## Provider Details

| Field | Value |
|-------|-------|
| **Provider name** | `b-ai` |
| **Base URL** | `https://api.b.ai/v1` |
| **Auth** | Bearer token (`sk-...`) |
| **API compatibility** | OpenAI-compatible `/v1/models`, `/v1/chat/completions` |
| **Models available** | 47 total |
| **Models in fallback chain** | 16 (selected for quality/diversity) |

## 16 Models Selected for Fallback Chain (in order)

```yaml
- provider: b-ai
  model: minimax-m3
- provider: b-ai
  model: minimax-m2.7
- provider: b-ai
  model: glm-5.3
- provider: b-ai
  model: glm-5.3-flash
- provider: b-ai
  model: gpt-5.4
- provider: b-ai
  model: gpt-5.5
- provider: b-ai
  model: claude-sonnet-5
- provider: b-ai
  model: claude-haiku-4.5
- provider: b-ai
  model: gemini-3.5-flash
- provider: b-ai
  model: gemini-3-flash
- provider: b-ai
  model: qwen3.8-flash
- provider: b-ai
  model: qwen3.8-max
- provider: b-ai
  model: deepseek-v4.1-flash
- provider: b-ai
  model: deepseek-v4-pro
- provider: b-ai
  model: kimi-k3
- provider: b-ai
  model: mimo-v2.5
```

Selection criteria: diverse model families (Minimax, GLM, GPT-5.x, Claude, Gemini, Qwen, DeepSeek, Kimi, Mimo), mix of reasoning/flash variants, all free.

## Config Pattern (config.yaml)

To make b-ai show up in the `/model` PICKER (not just the fallback chain), the
`providers:` block must carry a `models:` list so the picker has something to
display; a bare `base_url` + `api_key` block does not populate a model list.
Prefer `key_env:` over a literal `api_key:` (the key then lives in the profile's
`.env`, not in chat-visible config).

```yaml
providers:
  b-ai:
    base_url: https://api.b.ai/v1
    key_env: B_AI_API_KEY          # real key in ~/.hermes/profiles/<name>/.env
    models:
    - minimax-m3
    - minimax-m2.7
    - glm-5.3
    # ... full 16-model list (plain string IDs are accepted and normalized) ...
    - mimo-v2.5

fallback_providers:
  # ... existing 9 providers ...
  - provider: b-ai
    model: minimax-m3
    base_url: https://api.b.ai/v1
  # ... 15 more b-ai entries ...
```

**Key points:**
- `providers:` block defines base_url + (key_env OR api_key) + `models:` list once
- `models:` accepts a plain list of string IDs (normalized to dict shape internally)
- `key_env:` resolves from the named profile's own `.env`, not the global one
- Each fallback entry references `provider: b-ai` with specific model
- Order in fallback_providers = priority order (first tried first)
- b.ai entries placed after KiloCode (positions 10-25) so KiloCode gateway is preferred

## Verification Protocol for New Providers

```bash
# 1. Test API reachable + models list
curl -s -H "Authorization: Bearer $KEY" https://api.b.ai/v1/models | jq '.data | length'
# Expected: 47

# 2. Test chat completion
curl -s -X POST "https://api.b.ai/v1/chat/completions" \
  -H "Authorization: Bearer $KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"minimax-m3","messages":[{"role":"user","content":"test"}],"max_tokens":10}'
# Expected: valid completion response

# 3. Verify in Hermes config
grep -A2 "provider: b-ai" /home/successbrian/.hermes/config.yaml
# Should show 16 entries with correct models

# 4. Run fallback chain verification
python3 -c "
import yaml
with open('/home/successbrian/.hermes/config.yaml') as f:
    c = yaml.safe_load(f)
fallbacks = c.get('fallback_providers', [])
b_ai = [f for f in fallbacks if f.get('provider') == 'b-ai']
print(f'b-ai fallbacks: {len(b_ai)}')
print(f'Total fallbacks: {len(fallbacks)}')
"
```

## Common Pitfalls

| Issue | Fix |
|-------|-----|
| Using `b-ai/free` as model name | Use actual model IDs from `/v1/models` (e.g., `minimax-m3`) |
| Missing provider block under `providers:` | Add `providers.b-ai` with base_url + api_key |
| b-ai missing from `/model` under a named profile | Named profiles don't inherit the default profile's `providers:`/`fallback_providers:` — add the block to `~/.hermes/profiles/<name>/config.yaml` too (default config is `~/.hermes/config.yaml` only) |
| Trailing slash in base_url | Use `https://api.b.ai/v1` not `https://api.b.ai/v1/` |
| Wrong auth header format | Use `Authorization: Bearer sk-...` |

## All 47 Available Models (from API)

```
minimax-m3, minimax-m2.7, glm-5.1, glm-5.2, gpt-5.6-sol, gpt-5.6-terra,
gpt-5.6-luna, gpt-5.5, gpt-5.5-instant, gpt-5.4, gpt-5.2, gpt-5.4-pro,
gpt-5.4-mini, gpt-5-mini, gpt-5.4-nano, gpt-5-nano, claude-fable-5.1,
claude-fable-5, claude-opus-5, claude-opus-4.8, claude-opus-4.7,
claude-opus-4.6, claude-opus-4.5, claude-sonnet-5, claude-sonnet-4.6,
claude-sonnet-4.5, claude-haiku-4.5, gemini-3.1-pro, gemini-3-flash,
gemini-3.5-flash-lite, gemini-3.6-flash, hy3, mimo-v2.5, glm-5.3-flash,
kimi-k2.6, glm-5.3, mimo-v2.5-pro, hy4-preview, kimi-k3, qwen3.8-flash,
qwen3.8-max, qwen3.8-27b, deepseek-v4.1-flash, gpt-6-astra,
gemini-3.8-flash, deepseek-v4-pro, gemini-3.5-flash
```

## Total Fallback Chain (Post-Integration)

| Provider | Models | Position |
|----------|--------|----------|
| OpenRouter | 3 | 1-3 |
| DeepSeek | 1 | 4 |
| KiloCode | 5 | 5-9 |
| **b.ai** | **16** | **10-25** |
| **Total** | **25** | — |

Zero paid APIs required. Chain auto-escalates through all 25.