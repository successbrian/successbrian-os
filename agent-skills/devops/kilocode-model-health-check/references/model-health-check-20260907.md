# KiloCode Model Health Check — 2026-09-07

**Checked at:** 2026-09-07T23:09:11.126902+00:00

## Summary
- **Total models:** 15
- **OK:** 1
- **Rate limited:** 1
- **Error/Unavailable:** 13
- **OK rate:** 6.7% (1/15)

## Current OK Model
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` — 1151ms latency, responded "PING"

## Degradation Deltas vs Prior Run (11:02 UTC same day)
| Metric | Previous (11:02 UTC) | Current (23:09 UTC) | Delta |
|--------|----------------------|---------------------|-------|
| OK models | 2 | 1 | **-1** ⬇️ |
| Rate limited | 2 | 1 | -1 |
| Error/unavailable | 11 | 13 | **+2** ⬆️ |
| Total models | 15 | 15 | 0 |

**Degradation detected:** One fewer healthy model, two more models now in error state. Delta reported to Brian per session delta principle.

## Models by Status

### OK (1 model)
- `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` — fast tier, 1151ms

### BAD_RESPONSE (4 models)
- `nvidia/nemotron-3-ultra-550b-a55b:free` — reasoning tier, 738ms, unexpected response
- `nvidia/nemotron-3-super-120b-a12b:free` — reasoning tier, 905ms, "The user says: \"\""
- `stepfun/step-3.7-flash:free` — reasoning tier, 1841ms, empty response
- `kilo-auto/free` — router tier, 925ms, responded "PONG" (unexpected)

### EXCEPTION (3 models)
- `cohere/north-mini-code:free` — coding tier, 0ms, `'NoneType' object has no attribute 'strip'`
- `dots-studio/dots-3-note-preview:free` — fast tier, 0ms, `'NoneType' object has no attribute 'strip'`
- `cohere/north-mini-code:free` — parsing failure

### RATE_LIMITED (1 model)
- `thinkingmachines/inkling:free` — reasoning tier, 626ms, "Daily limit reached"

### ERROR - HTTP 404 (3 models - model removed/unavailable)
- `minimax/minimax-m3:free` — reasoning tier, 240ms, "The requested model 'minimax/minimax-m3:free' does not exist"
- `minimax/minimax-m2.7:free` — reasoning tier, 294ms, "The requested model 'minimax/minimax-m2.7:free' does not exist"
- `tencent/hy3:free` — fast tier, 296ms, "The requested model is currently unavailable"

### ERROR - HTTP 402 (3 models - paid model credits required)
- `kilo-auto/balanced` — router tier, 2265ms, "Paid Model - Credits Required"
- `kilo-auto/efficient` — router tier, 1412ms, "Paid Model - Credits Required"
- `kilo-auto/frontier` — router tier, 265ms, "Paid Model - Credits Required"

## Recommendations
- **fast:** `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` (1 available, 1151ms)
- No available models in reasoning, coding, or router tiers beyond the single fast model

## Delta Degradation Detection
This check represents a degradation delta: OK count decreased from 2 to 1, and error/unavailable count increased from 11 to 13. Per the session delta principle, this should be reported to Brian as a change for the worse.

**Comparison baseline:** Last stable run stored in AnythingLLM SBOS Tools & Services workspace (`sbos-tools-services`). Current run at 23:09 UTC vs prior at 11:02 UTC same day (12-hour interval).

## Escalation (Priority 1 - Immediate Brian notification)
- Operational count dropped to 1/15 models (was 2/15 at 11:02 UTC)
- Error/unavailable models increased from 11 to 13
- Primary reasoning models (nemotron-3-ultra-550b and nemotron-3-super-120b) both showing BAD_RESPONSE
- This delta indicates free model list instability requiring investigation

## Prevention
- Run health checks on scheduled cron (0 6,12,18 * * *)
- Persist last-known-stable results in AnythingLLM for delta comparison
- When OK count drops below 2, investigate immediately — free model tier stability is compromised
- Consider diversifying across multiple LLM providers beyond KiloCode
- Add NOT NULL constraint on occupation field in people_unified to prevent enrichment routing failures