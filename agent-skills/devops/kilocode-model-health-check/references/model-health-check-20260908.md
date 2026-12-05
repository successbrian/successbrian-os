# Model Health Check — Sep 8, 2026

**Checked at:** 2026-09-08T05:09:35 UTC

## Summary
- Total models tested: 15
- OK: 1 (`kilo-auto/free`)
- Rate Limited: 1 (`thinkingmachines/inkling:free`)
- Errors: 13
- Best available: `kilo-auto/free` (router tier, 1273ms)

## Key Degradation Detected
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`: **OK → BAD_RESPONSE** (degraded between Sep 7 and Sep 8 health checks)
- Previously the only healthy reasoning model; its degradation removes the primary reasoning option from the free model pool

## All Model Results
| Model | Status | Latency (ms) |
|-------|--------|-------------|
| nvidia/nemotron-3-ultra-550b-a55b:free | BAD_RESPONSE | 2976 |
| nvidia/nemotron-3-super-120b-a12b:free | BAD_RESPONSE | 588 |
| minimax/minimax-m3:free | ERROR | 251 |
| minimax/minimax-m2.7:free | ERROR | 334 |
| thinkingmachines/inkling:free | RATE_LIMITED | 649 |
| stepfun/step-3.7-flash:free | BAD_RESPONSE | 3301 |
| cohere/north-mini-code:free | EXCEPTION | 0 |
| kwaipilot/kat-coder-pro-v2.5:free | ERROR | 251 |
| dots-studio/dots-3-note-preview:free | EXCEPTION | 0 |
| tencent/hy3:free | ERROR | 247 |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | BAD_RESPONSE | 826 |
| kilo-auto/free | OK | 1273 |
| kilo-auto/balanced | ERROR | 2427 |
| kilo-auto/efficient | ERROR | 1127 |
| kilo-auto/frontier | ERROR | 287 |

## Recommendations
- **router**: `kilo-auto/free` (1273ms, 1 available)
- **fast**: `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` — **DEGRADED**, previously only healthy reasoning model

## Delta Degradation (vs Sep 7, 2026)
- `nemotron-3-nano-omni-30b-a3b-reasoning:free`: OK → BAD_RESPONSE
- `kilo-auto/free`: BAD_RESPONSE → OK (improved)
- All other models: status unchanged

## Escalation Notes
- Priority 2: Operational count 4-7/15 models with isolated failures
- Delta degradation: Single model transitioning from GOOD to BAD state since last check
- Recommendation: Evaluate alternative reasoning models; `kilo-auto/free` is currently the only OK option

## Verification Queries
```bash
# Check operational model count
grep -A 20 "MODEL HEALTH SUMMARY" /home/agents/workspace/config/model-health.json | grep "OK:"

# Review specific failure patterns
grep "BAD_RESPONSE\|EXCEPTION\|ERROR" /home/agents/workspace/config/model-health.json | head -10
```