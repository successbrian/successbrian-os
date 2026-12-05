# Model Health Check Results — Sep 3, 2026 01:07 UTC

## Summary
**1/15 models OK** — Severe degradation, **UNCHANGED from Sep 2 17:14 UTC check**

## Per-Model Results

| Model | Status | Latency | Notes |
|-------|--------|---------|-------|
| nvidia/nemotron-3-ultra-550b-a55b:free | BAD_RESPONSE | 1196ms | Prompt template drift: "The user asks: \"" |
| nvidia/nemotron-3-super-120b-a12b:free | BAD_RESPONSE | 1564ms | Prompt template drift: "The user says: \"" |
| minimax/minimax-m3:free | RATE_LIMITED | 626ms | Daily limit reached |
| minimax/minimax-m2.7:free | EXCEPTION | 0ms | Script bug: `'NoneType' object has no attribute 'strip'` |
| thinkingmachines/inkling:free | RATE_LIMITED | 643ms | Daily limit reached |
| stepfun/step-3.7-flash:free | BAD_RESPONSE | 1727ms | Empty response |
| cohere/north-mini-code:free | EXCEPTION | 0ms | Script bug: `'NoneType' object has no attribute 'strip'` |
| kwaipilot/kat-coder-pro-v2.5:free | ERROR (404) | 313ms | Model removed from API |
| dots-studio/dots-3-note-preview:free | EXCEPTION | 0ms | Script bug: `'NoneType' object has no attribute 'strip'` |
| tencent/hy3:free | ERROR (404) | 253ms | **Removed from API entirely Aug 31** |
| **nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free** | **OK** | **1268ms** | **ONLY WORKING MODEL** |
| kilo-auto/free | EXCEPTION | 0ms | Script bug: `'NoneType' object has no attribute 'strip'` |
| kilo-auto/balanced | ERROR (401) | 263ms | **PAID_MODEL_AUTH_REQUIRED — shifted to paid** |
| kilo-auto/efficient | ERROR (401) | 253ms | **PAID_MODEL_AUTH_REQUIRED — shifted to paid** |
| kilo-auto/frontier | ERROR (401) | 275ms | **PAID_MODEL_AUTH_REQUIRED — shifted to paid** |

## Delta vs Prior Check (Sep 2 17:14 UTC)
**NO DELTA DEGRADATION** — Status identical:
- Same 1/15 OK count
- Same failure patterns across all models
- Same single working model (nemotron-3-nano-omni)
- Same kilo-auto/* 401 PAID_MODEL_AUTH_REQUIRED shift
- Same tencent/hy3 404 (confirmed removed Aug 31)

**Alert Policy Result:** [SILENT] — delta-only alerting means no Brian notification when status unchanged.

## Key Observations
1. **Nemotron 3 ultra/super**: BAD_RESPONSE is prompt template drift (KiloCode gateway issue), NOT authentication/availability. Responses start with "The user asks/says" instead of "PING".

2. **kilo-auto/* routers**: All three premium routers (balanced, efficient, frontier) now require paid auth. Only `kilo-auto/free` remains but has script parsing bug.

3. **Script bugs**: 4 models fail due to `'NoneType' object has no attribute 'strip'` — the health check script needs hardening for missing `choices` array in API response.

4. **Fleet impact**: Primary fallback chain (Nemotron ultra → super) broken. Auto-routers unusable. Reasoning lane = single model (nano-omni). Fleet relies on DeepSeek (funded) or fails silently.

5. **Sync count**: ~20 free models now = 15 true `:free` + 4 kilo-auto routers + `openrouter/free` (down from 21 Aug 31).

## Recommendations
1. Patch `model-health-check.py` to handle missing `choices` array (fixes 4 EXCEPTION false negatives)
2. Drop `kilo-auto/{balanced,efficient,frontier}` from free_models list until Kilo clarifies 401 shift
3. Verify Nemotron 3 ultra/super manually; if BAD_RESPONSE persists 24h+, route reasoning through `minimax-m3:free` (when not rate-limited)
4. Reasoning lane needs fallback tier below nano-omni