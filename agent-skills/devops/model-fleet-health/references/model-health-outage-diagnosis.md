# Complete Gateway Outage Diagnosis — 2026-09-17 Case Study

Two complete KiloCode gateway outages occurred on 2026-09-17 (05:04 CT and 23:01 CT), 18 hours apart. This document records the diagnostic pattern for future reference.

## What "Complete Outage" Looks Like

All 15 tested models return non-OK status in a single check. Unlike individual model failures, the errors span multiple types AND multiple providers simultaneously.

## Error Distribution During Outage

| Error Type | Models Affected | What It Looks Like |
|---|---|---|
| BAD_RESPONSE | nemotron-3-ultra, nemotron-3-super, step-3.7-flash, nano-omni | Returns garbage/empty instead of model output |
| HTTP 402 | kilo-auto/balanced, kilo-auto/efficient, kilo-auto/frontier | All routers: Paid Model - Credits Required |
| HTTP 404 | minimax-m3, minimax-m2.7, tencent/hy3, kwaipilot/kat-coder | Model does not exist across providers |
| EXCEPTION | cohere/north-mini-code, dots-studio/dots-3, kilo-auto/free | Python crash: NoneType has no attribute strip |

## Why This Is a Gateway Problem, Not Model Problems

1. Simultaneity — 5+ providers returning errors in the same 60-second test window
2. Error type diversity — Individual model issues do not produce 404s, 402s, and NoneType crashes at once
3. Router correlation — All kilo-auto routers returning 402 means the auto-routing layer is dead, not individual models
4. Cross-provider 404 — minimax, tencent, AND kwaipilot do not vanish simultaneously from unrelated APIs

## Recovery Pattern Observed

Both outages self-resolved between 6-hour check intervals:
- 05:04 CT: 0/15 OK → 11:04 CT: 1/15 OK (nano-omni recovered) → 23:01 CT: 0/15 OK (nano-omni re-failed)
- Pattern: intermittent recovery without intervention, but chronic instability

## Escalation Protocol

When 0/15 OK detected:
1. Immediate — Report to Brian (this is MORE critical than 2/15 — zero models = no fallback exists)
2. Verify gateway — Direct curl test to KiloCode API (not individual models)
3. Check env vars — DEEPSEEK_FUNDED may not be set in cron environment
4. Check account — KiloCode wallet/credit status
5. Document — See this file; log outcome with timestamps
6. Do NOT debug individual model configs — failure is upstream

## Resolution Tracking

| Instance | Time | Resolution | Duration |
|---|---|---|---|
| Outage 1 | Sep 17 05:04 CT | Self-resolved by 11:04 CT | ~6 hours |
| Outage 2 | Sep 17 23:01 CT | TBD (check next cron) | Ongoing |