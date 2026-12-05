# Free Model Health Crisis — Sep 16, 2026

## Event Summary

**Date:** 2026-09-16 11:00 UTC
**Script:** `/home/agents/workspace/scripts/model-health-check.py`
**Result:** 0/15 free models healthy through Kilo Code gateway

## Timeline

| Time (UTC) | OK Count | Details |
|------------|----------|---------|
| 05:08 | 1/15 | kilo-auto/free OK (1057ms); all others error |
| 11:00 | 0/15 | kilo-auto/free EXCEPTION; all others unchanged |

## Detailed Results (11:00 UTC)

### BAD_RESPONSE (5 models)
| Model | Latency | Error |
|-------|---------|-------|
| nvidia/nemotron-3-ultra-550b-a55b:free | 1613ms | Unexpected response |
| nvidia/nemotron-3-super-120b-a12b:free | 619ms | Unexpected response (empty) |
| nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free | 697ms | Unexpected response (empty) |
| stepfun/step-3.7-flash:free | 1911ms | Unexpected response (empty) |
| nvidia/nemotron-3.5-lightning:free | Not tested (not in script list) | — |

### HTTP 404 — Removed from API (5 models)
| Model | Latency |
|-------|---------|
| minimax/minimax-m3:free | 265ms |
| minimax/minimax-m2.7:free | 290ms |
| thinkingmachines/inkling:free | 272ms |
| tencent/hy3:free | 310ms |
| kwaipilot/kat-coder-pro-v2.5:free | 266ms |

### HTTP 402 — Paid Despite Free Listing (3 models)
| Model | Latency |
|-------|---------|
| kilo-auto/balanced | 2586ms |
| kilo-auto/efficient | 453ms |
| kilo-auto/frontier | 274ms |

### EXCEPTION — Gateway Returning Empty (3 models)
| Model | Error |
|-------|-------|
| cohere/north-mini-code:free | 'NoneType' object has no attribute 'strip' |
| dots-studio/dots-3-note-preview:free | 'NoneType' object has no attribute 'strip' |
| kilo-auto/free | 'NoneType' object has no attribute 'strip' |

## Root Cause Analysis

1. **kilo-auto/free EXCEPTION:** The NoneType strip error on THREE different models simultaneously indicates a gateway-side issue — likely the API returning empty/null responses rather than model-specific failures. Check API key validity and gateway health.

2. **HTTP 402 on kilo-auto routers:** Despite being listed in `kilocode-gateway.json` `free_models` with `"is_free": true`, Kilo Code treats these as paid models and requires credits. The `free_models` listing is NOT a guarantee of free access.

3. **HTTP 404 models:** Confirmed removed from Kilo Code API. Should be purged from gateway config and fallback chains.

4. **BAD_RESPONSE models:** Nemotron series returning garbled/unexpected responses — possible gateway routing issue on Kilo Code side.

## Impact Assessment

- **All free model fallbacks through Kilo Code are non-functional** as of 11:00 UTC Sep 16.
- **DeepSeek v4-pro (funded primary)** remains the working path — verify all agent configs have DeepSeek as primary.
- **Ollama** was removed from workflows (Brian directive Sep 10) — no local fallback available.
- **Ecosystem impact:** Any cron job, worker, or agent relying on free Kilo Code models is currently without a working LLM path.

## Resolution

- Report sent to Brian at 11:00 UTC.
- AnythingLLM doc pushed: `model-health-20260916-1100` in `sbos-tools-services` workspace (id=25).
- `/home/agents/workspace/config/model-health.json` updated with latest results.
- `llm-resilience` skill updated with crisis documentation and verification pattern changes.

## Recommendations

1. **Immediate:** Verify DeepSeek v4-pro is serving as primary in all agent configs
2. **Short-term:** Update `kilocode-gateway.json` to remove HTTP 404 models from free_models list
3. **Long-term:** Add automated degradation detection between model-health-check runs
4. **Investigate:** Gateway-side issue causing EXCEPTION/NoneType pattern on multiple models simultaneously
