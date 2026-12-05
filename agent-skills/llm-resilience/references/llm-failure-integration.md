# LLM Failure Auto-Fix Integration

How free model intelligence feeds into automated LLM failure recovery (Sep 3 2026)

## Integration Overview

The free-model-offer-intel system now works in tandem with an automated LLM failure detection and auto-fix system:

1. **free-model-offer-intel** discovers currently available free LLM models via:
   - OpenRouter API (keystone signal)
   - Hugging Face newest models
   - Hacker News Algolia
   - Reddit (best-effort)

2. **llm-resilience** skills automatically:
   - Detect LLM provider failures (DeepSeek auth errors, rate limits, etc.)
   - Research currently available FREE fallbacks using intel from free-model-offer-intel
   - Update ecosystem configuration to use the fallbacks
   - Restart affected services to maintain operation
   - Provide 30-minute monitoring for continuous protection

## Data Flow

```
free-model-offer-intel 
     ↓ (discovers free models)
[public.free_model_offers table]
     ↓ 
llm-resilience queries this table when LLM failures detected
     ↓
System applies highest-priority free fallback:
   1. kilocode/kilo-auto/free (local, no key)
   2. kilocode/nvidia/nemotron-3-ultra:free (local, 1M context)
   3. kilocode/minimax/minimax-m3:free (local, GMICloud)
   4. openrouter/grok-4.20-reasoning:free (free tier)
     ↓
Services continue operating using free/local models
```

## Implementation Notes

- The free model intel system provides the "research" capability for the auto-fix system
- LLM resilience system prioritizes LOCAL/NO-KEY fallbacks first (like Kilocode gateway) to avoid creating new key dependencies
- Both systems work together to maintain ecosystem resilience without manual intervention
- See `llm-failure-fixer` and `llm-failure-auto-fixer` skills for implementation details

## Related Files

- `/home/successbrian/.hermes/profiles/altair/skills/devops/llm-failure-fixer/`
- `/home/successbrian/.hermes/profiles/altair/skills/devops/llm-failure-auto-fixer/`
- `/home/successbrian/scripts/free_model_scout.py`
- `/home/successbrian/scripts/fix_llm_failures.py`
- `/home/successbrian/scripts/llm_failure_auto_fixer.py`