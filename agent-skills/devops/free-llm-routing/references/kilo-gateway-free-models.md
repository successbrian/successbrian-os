# Kilo Gateway Free Models — Live Catalog (v7.1.9, Sep 14 2026)

## Source
`kilo models` command output from K11-Alpha (Tailscale network, Kilo Gateway oauth auth).

## Zero-Key Models (17 total) — K11-Alpha Local Network Only

All models work via `https://kilo.ai/api/gateway` with **NO API KEY** from K11-Alpha.

### Auto-Routing (5)
- `kilo/kilo-auto/balanced` — balanced quality/speed
- `kilo/kilo-auto/efficient` — faster, lower quality
- `kilo/kilo-auto/free` — auto-selects free model
- `kilo/kilo-auto/frontier` — best quality
- `kilo/kilo-auto/small` — fastest, smallest

### NVIDIA Nemotron 3 (3) — Strongest Free Models
| Model ID | Params | Context | Best For |
|----------|--------|---------|----------|
| `kilo/nvidia/nemotron-3-ultra-550b-a55b:free` | 550B | 1M | Reasoning, long context, complex code |
| `kilo/nvidia/nemotron-3-super-120b-a12b:free` | 120B | 128K | Reasoning, coding |
| `kilo/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` | 30B | — | Reasoning, fast |

### Poolside (2) — Coding Specialists
| Model ID | Context | Best For |
|----------|---------|----------|
| `kilo/poolside/laguna-s-2.1:free` | 32K | Coding, refactoring |
| `kilo/poolside/laguna-xs-2.1:free` | 32K | Lightweight coding |

### Other Free Models (7)
| Model ID | Provider | Context | Notes |
|----------|----------|---------|-------|
| `kilo/cohere/north-mini-code:free` | Cohere | 32K | Coding |
| `kilo/dots-studio/dots-3-note-preview:free` | Dots Studio | 32K | Notes/summarization |
| `kilo/inclusionai/ling-3.0-flash-fin:free` | InclusionAI | 32K | Finance (**reasoning_only**) |
| `kilo/inclusionai/ling-3.0-flash-sante:free` | InclusionAI | 32K | Health (**reasoning_only**) |
| `kilo/inclusionai/ling-3.0-flash-vl:free` | InclusionAI | 32K | Vision (**reasoning_only**) |
| `kilo/liquid/lfm-2.5-2.6b:free` | Liquid AI | 32K | General |
| `kilo/nex-agi/nex-n2.5-mini:free` | Nex AGI | 32K | General |
| `kilo/nex-agi/nex-n2.5-pro:free` | Nex AGI | 32K | General |
| `kilo/stepfun/step-3.7-flash:free` | StepFun | 32K | Fast |
| `kilo/thinkingmachines/inkling-small:free` | Thinking Machines | 32K | General |

## Non-Anthropic Model Families (28+ models, key required)
- `kilo/google/gemini-*` — Gemini 2.5/3.x flash, pro
- `kilo/meta-llama/llama-*` — Llama 3.1/3.2/3.3/4.x
- `kilo/mistralai/*` — Mistral, Codestral, Devstral, Ministral
- `kilo/microsoft/phi-4` — Microsoft Phi-4
- `kilo/minimax/*` — MiniMax M1-M3
- `kilo/moonshotai/kimi-latest` — Kimi
- `kilo/x-ai/grok-latest` — Grok
- `kilo/openai/gpt-*` — GPT variants
- `kilo/cohere/*` — Command R/A
- `kilo/amazon/nova-*` — Nova models
- `kilo/bytedance-seed/*` — Seed models
- `kilo/aion-labs/*` — Aion models
- `kilo/anthracite-org/magnum-v4-72b` — Magnum

## Usage Patterns
```bash
# Auto-free routing (recommended default)
kilo run --model "kilo/kilo-auto/free" "Task"

# Coding specialist
kilo run --model "kilo/poolside/laguna-s-2.1:free" "Refactor this Python function"

# Long context reasoning (1M tokens)
kilo run --model "kilo/nvidia/nemotron-3-ultra-550b-a55b:free" "Analyze this 500KB codebase"

# Fast iteration
kilo run --model "kilo/thinkingmachines/inkling-small:free" "Quick answer"
```

## ⚠️ Critical Warnings
1. **Reasoning-only models** (`ling-3.0-flash-fin/sante/vl:free`) return `content: null` with output in `message.reasoning` — **NOT suitable for agent fallbacks** that read `content`
2. **Nemotron 3 Ultra** may require payment despite `:free` tag — verify before relying
3. **ALL models ONLY work from K11-Alpha local network** (Tailscale) where `kilo.ai/api/gateway` resolves
4. **NOT for Hermes upgrades** — Brian's v11 vibe coding tool only
5. **No Anthropic/Claude** — Brian directive: use Kilo Gateway non-Anthropic models only
6. **Groq blocked** — Cloudflare 403-1010 on `/v1/chat/completions` (IP ban), key valid but completions fail
7. **OpenRouter broken** — placeholder API key in `.env`
8. **DeepSeek hard stop** — balance -$0.35, no fallback