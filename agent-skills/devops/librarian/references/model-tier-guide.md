# Ecosystem Model Tier Guide
**Status:** Live ranking as of 2026-08-30
**Source:** KiloCode API live sync + Ollama local probe

---

## Tier 1 — InstantlyClaw (DeepSeek, NOT Brian's bill)

| Model | $/1M prompt | $/1M completion | Context | Max output |
|---|---|---|---|---|
| deepseek/deepseek-v4-pro | $1.60 | $3.20 | 1M | 384k |
| deepseek/deepseek-v4-flash | $0.14 | $0.28 | 1M | 384k |

**Use:** Complex reasoning, strategy, code. InstantlyClaw owns the bill — Brian is a renter. Never flag DeepSeek billing to Brian.

---

## Tier 2 — KiloCode FREE (Brian's account, $0)

### Tier 2A — Elite free (use first)
| Model | Context | Max output | Best for |
|---|---|---|---|
| minimax/minimax-m3:free | 1M | 1M | Anything. Default free choice. |
| nvidia/nemotron-3-ultra-550b-a55b:free | 1M | 64k | Complex multi-step reasoning |
| minimax/minimax-m2.7:free | 196k | 196k | General purpose |
| thinkingmachines/inkling:free | 1M | 262k | Reasoning, long context |
| nvidia/nemotron-3-super-120b-a12b:free | 262k | 236k | Previous default, still excellent |
| stepfun/step-3.7-flash:free | 262k | 262k | Fast, balanced, coding |

### Tier 2B — Good free (use when 2A unavailable)
| Model | Context | Max output | Notes |
|---|---|---|---|
| thinkingmachines/inkling-small:free | 1M | 262k | Smaller inkling |
| dots-studio/dots-3-note-preview:free | 512k | 461k | Huge max output |
| tencent/hy3:free | 262k | 128k | Decent |
| cohere/north-mini-code:free | 256k | 64k | Coding focused |

### Tier 2C — Last resort (avoid unless everything else down)
| Model | Context | Max output | Notes |
|---|---|---|---|
| kilo-auto/free | 256k | 10k | Wild card auto-router |
| poolside/laguna-s-2.1:free | 262k | 32k | Small output |
| poolside/laguna-xs-2.1:free | 262k | 32k | Smaller |
| inclusionai/ling-3.0-flash-fin:free | 262k | 32k | Small |
| nvidia/nemotron-3.5-lightning:free | 1M | 64k | Weak max output |
| nvidia/nemotron-3-nano-omni-30b:free | 256k | 64k | Small reasoning |
| nvidia/nemotron-3.5-content-safety:free | 128k | 8k | NOT for general use |
| liquid/lfm-2.5-2.6b:free | 65k | 8k | Tiny, last resort |
| openrouter/free | 200k | — | Wild card |

### Auto-routers
| Model | Context | Max output | Notes |
|---|---|---|---|
| kilo-auto/frontier | 1M | 128k | Best auto-router |
| kilo-auto/balanced | 1M | 64k | Balanced auto-router |
| kilo-auto/efficient | 1M | 64k | Efficiency auto-router |
| kilo-auto/free | 256k | 10k | Last resort |

---

## Tier 3 — Penny & Morpheus (LOCAL llama-server, $0)

| Name | Model | Quant | VRAM | Use |
|---|---|---|---|---|
| **PENNY** | qwen2.5:7b | Q6_K | ~6GB | 80% of scraping — directory pages, listings, simple pages |
| **MORPHEUS** | qwen2.5:14b | Q6_K | ~12GB | 20% of scraping — LinkedIn, obituaries, complex JS (DEPLOYED) |

**Penny:** Running NOW on K11 via llama-server (Vulkan, 780M iGPU) on port 11438, ctx 16K. Fastest, free, no API cost.
**Morpheus:** DEPLOYED 2026-09-27 — llama-server (Vulkan, 780M iGPU) on port 11437, ctx 32K. Altair's default chat model.
(Superseded 2026-09-29: "via Ollama on port 11434", "NOT YET DEPLOYED", "Needs ollama pull qwen2.5:14b" — Ollama retired for these; both serve via llama-server.)

---

## Tier 4 — AnythingLLM Embeddings (LOCAL, $0)

| Model | Use |
|---|---|
| qwen2.5:7b (AnythingLLM) | Knowledge base Q&A in AnythingLLM workspaces |

Separate from Penny — different quantization, different purpose.

---

## Quick Decision Guide

```
COMPLEX REASONING / STRATEGY / CODE
  → deepseek-v4-pro (InstantlyClaw) FIRST
  → nemotron-3-ultra-550b:free if DeepSeek down

LONG DOCUMENT PROCESSING
  → minimax-m3:free (KiloCode)
  → deepseek-v4-flash (cheap + long)

GENERAL PURPOSE
  → minimax-m2.7:free (current session)

BULK SCRAPING — SIMPLE
  → PENNY (qwen2.5:7b local llama-server :11438)

BULK SCRAPING — COMPLEX
  → MORPHEUS (qwen2.5:14b local llama-server :11437)

KNOWLEDGE BASE Q&A
  → AnythingLLM (qwen2.5:7b)

EVERYTHING ELSE DOWN
  → kilo-auto/free
```

---

## Live Sync Command
```bash
curl -s "https://api.kilo.ai/api/gateway/models" \
  -H "Authorization: Bearer $KILOCODE_API_KEY" | python3 -c "
import sys,json
data = json.load(sys.stdin)
models = data.get('data',[])
for m in sorted(models, key=lambda x: x.get('pricing',{}).get('prompt','9')):
    i=m.get('id',''); p=m.get('pricing',{})
    ctx=m.get('context_length',''); mt=m.get('top_provider',{}).get('max_completion_tokens','')
    free=':free' in i; tier='FREE' if free else 'PAID'
    print(f'{tier:4s} {i:65s} ctx:{ctx:>10} max:{mt:>10}')
"
```
