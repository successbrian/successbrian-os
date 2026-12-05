# Kilocode Gateway — 369+ Free Model Availability (Sep 2026)

Verified Kilocode gateway health and model availability from the 2026-09-04 session.

## Gateway Status

- **Status**: HEALTHY
- **Reachable**: `https://api.kilo.ai/api/gateway/models`
- **Response**: JSON with `data` array of 369+ model entries
- **API Key**: Not required for free local models
- **Last Verified**: 2026-09-04T05:14:39 CDT

## Free Local Models (Kilocode Gateway)

Primary models (available and tested):

| Model ID | Notes |
|----------|-------|
| `kilo-auto/free` | Primary/default free model |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | 550B parameter, ultra-capable |
| `nvidia/nemotron-3-super-120b-a12b:free` | 120B parameter, super-capable |
| `nvidia/nemotron-3.5-lightning:free` | 3.5B, lightning-fast |
| `minimax/minimax-m3:free` | Multimodal capable |
| `minimax/minimax-m2.7:free` | Text-focused |
| `poolside/laguna-s-2.1:free` | Code-specialized |

## OpenRouter Free Models (Secondary Fallback)

| Model ID | Notes |
|----------|-------|
| `openrouter/grok-4.20-reasoning:free` | Reasoning-optimized |
| `google/gemini-2.5-flash:free` | Flash speed |
| `meta-llama/llama-3.3-8b-instruct:free` | Instruction-tuned |
| `microsoft/phi-4-reasoning:free` | Reasoning-focused |

## Verification Commands

```bash
# Test Kilocode gateway health
curl -s --max-time 10 https://api.kilo.ai/api/gateway/models | python3 -c "import sys,json; d=json.load(sys.stdin); print('Models available:', len(d['data']))"

# Test a specific free model
curl -s --max-time 30 -H "Content-Type: application/json" \
  -d '{"model":"kilo-auto/free","messages":[{"role":"user","content":"Say hello"}],"max_tokens":20}' \
  https://api.kilo.ai/v1/chat/completions | python3 -c "import sys,json; d=json.load(sys.stdin); print('Response:', d['choices'][0]['message']['content'])"
```

## Model Selection Guidelines

| Task Type | Recommended Model |
|-----------|-------------------|
| General chat & queries | `kilo-auto/free` |
| Complex reasoning | `nvidia/nemotron-3-ultra-550b-a55b:free` |
| Code assistance | `poolside/laguna-s-2.1:free` |
| Lightweight queries | `nvidia/nemotron-3.5-lightning:free` |
| Multimodal | `minimax/minimax-m3:free` |