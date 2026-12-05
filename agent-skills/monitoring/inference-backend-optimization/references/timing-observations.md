# Timing Observations — Sep 2026 Auto-Huddle Run

**Environment:** CPU-only Ollama with qwen2.5:1.5b model
**Script:** auto_huddle.py — post-shift-exec mode, 9 VPs, 3 rounds

## Observed Performance

| Metric | Value |
|---|---|
| Per-token generation time | ~30+ seconds |
| Generations needed (9 VPs × 3 rounds + voting + synthesis) | 30+ calls |
| Total runtime before timeout | 180+ seconds (3 min) |
| Mode detected | post-shift-exec |
| Active VPs loaded | 9 |
| LLM fallback chain | DeepSeek (negative balance) → Gemini (HTTP 400) → Ollama (CPU) |

## Key Learning

CPU-only Ollama inference is **too slow** for multi-round, multi-VP huddle deliberation in a cron context. Each LLM call requires 30+ seconds on CPU, making a full cycle require 15+ minutes — exceeding typical cron timeout windows (5-10 min).

## Recommended Actions

1. **Prefer API backends** (Gemini/DeepSeek) when keys are available and balanced
2. **If using Ollama locally:** require GPU acceleration or reduce scale (fewer VPs/rounds)
3. **Set generous timeouts** (≥ 180s) for initial runs in new environments
4. **Monitor first execution** for Ollama response delays before committing to multi-round modes

## Related Skills

- `inference-backend-optimization` — systemic guidance on Ollama CPU vs API backends for huddle scripts
- `deepseek-standing-order` — DeepSeek balance-negative hard stop detection