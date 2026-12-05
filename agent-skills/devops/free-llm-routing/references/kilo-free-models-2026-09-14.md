# Kilo Code CLI Free Models — Session 2026-09-14

## Live `kilo models` Output (2026-09-14)

### :free Models (17 total)

```
kilo/cohere/north-mini-code:free
kilo/dots-studio/dots-3-note-preview:free
kilo/inclusionai/ling-3.0-flash-fin:free
kilo/inclusionai/ling-3.0-flash-sante:free
kilo/inclusionai/ling-3.0-flash-vl:free
kilo/liquid/lfm-2.5-2.6b:free
kilo/nex-agi/nex-n2.5-mini:free
kilo/nex-agi/nex-n2.5-pro:free
kilo/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
kilo/nvidia/nemotron-3-super-120b-a12b:free
kilo/nvidia/nemotron-3-ultra-550b-a55b:free
kilo/nvidia/nemotron-3.5-content-safety:free
kilo/nvidia/nemotron-3.5-lightning:free
kilo/poolside/laguna-s-2.1:free
kilo/poolside/laguna-xs-2.1:free
kilo/stepfun/step-3.7-flash:free
kilo/thinkingmachines/inkling-small:free
```

### Non-Anthropic Model Families Available

| Provider | Models |
|----------|--------|
| kilo-auto | balanced, efficient, free, frontier, small |
| Google | gemini-2.5/3.x flash, pro, gemma-3/4 |
| Meta | llama-3.1/3.2/3.3/4.x |
| Mistral | mistral, codestral, devstral, ministral |
| Microsoft | phi-4 |
| MiniMax | M1-M3 |
| Moonshot | kimi-latest |
| xAI | grok-latest |
| OpenAI | gpt variants |
| Cohere | command R/A |
| Amazon | nova-* |
| ByteDance | seed-* |
| Aion Labs | aion-* |
| Anthracite | magnum-v4-72b |

## Key Constraints (Brian)

- **NO Anthropic/Claude** — explicitly excluded per Brian
- **NO Ollama** — removed Sep 10, 2026 (Brian directive)
- Kilo Gateway free models ONLY work from K11-Alpha local network (`https://kilo.ai/api/gateway`)
- Default model: `kilo/kilo-auto/balanced` (auto-routes)

## Usage Patterns

```bash
# Specific free model
kilo run --model "kilo/nvidia/nemotron-3-ultra-550b-a55b:free" "Task"

# Auto-free routing
kilo run --model "kilo/kilo-auto/free" "Task"

# Headless (BLOCKS - use terminal background=true)
terminal background=true notify_on_complete=true kilo run "Task"
```