# Session Detail: Free LLM Routing - Kilo Gateway Free Models (2026-09-13)

## Kilo Gateway Free Models Verified (17 total)
All :free models from `kilo models` command:

| Provider | Models |
|----------|--------|
| NVIDIA | nemotron-3-ultra-550b-a55b:free, nemotron-3-super-120b-a12b:free, nemotron-3-nano-omni-30b-a3b-reasoning:free, nemotron-3.5-lightning:free, nemotron-3.5-content-safety:free |
| Poolside | laguna-s-2.1:free, laguna-xs-2.1:free |
| Cohere | north-mini-code:free |
| Liquid AI | lfm-2.5-2.6b:free |
| Nex AGI | nex-n2.5-mini:free, nex-n2.5-pro:free |
| StepFun | step-3.7-flash:free |
| Thinking Machines | inkling-small:free |
| Dots Studio | dots-3-note-preview:free |
| InclusionAI | ling-3.0-flash-fin:free, ling-3.0-flash-sante:free, ling-3.0-flash-vl:free |

## Key Constraints
- **NO Anthropic/Claude** - Brian directive
- **NO Ollama** - Removed Sep 10, 2026 (Brian directive)
- **Kilo Gateway only** for zero-key models (local network only)
- **Default**: kilo/kilo-auto/free (auto-routing)

## Usage Patterns
```bash
# Specific free model
kilo run --model "kilo/nvidia/nemotron-3-ultra-550b-a55b:free" "Task"

# Auto-free routing
kilo run --model "kilo/kilo-auto/free" "Task"
```

## Router Status (Sep 12, 2026)
- Active chain: Ollama qwen2.5:7b → Kilo kilo-auto/free → 12 live Kilo free models (health-ranked)
- Groq: Cloudflare 403-1010 blocks completions endpoint
- OpenRouter: Placeholder API key, fallback broken
- DeepSeek: Balance -$0.35, HARD STOP