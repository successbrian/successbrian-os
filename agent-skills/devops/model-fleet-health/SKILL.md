---
name: model-fleet-health
description: Monitor and respond to KiloCode model fleet health changes.
version: 1.0.0
category: devops
tags: [kilocode, model-health, fleet-monitoring, gateway, fallback]
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Model Fleet Health Monitoring

When to use: cron model-health-check runs (every 6hrs), or gateway reports widespread failures, or cron jobs start failing with 404/402/timeout patterns.

See `references/model-churn.md` for confirmed API removals and volatile models.
See `references/model-health-outage-diagnosis.md` for complete gateway outage case study (Sep 17, 2026).

## Run Health Check
```bash
python3 /home/agents/workspace/scripts/model-health-check.py
# Output: per-model OK/BAD_RESPONSE/ERROR/EXCEPTION + summary
# Writes: /home/agents/workspace/config/model-health.json
```

## Interpret Failure Types

| Status | Meaning | Action |
|--------|---------|--------|
| OK | Model responding correctly | None |
| BAD_RESPONSE | Model responds but returns garbage/empty | Gateway routing issue, check Nemotron cluster |
| ERROR: HTTP 404 | Model REMOVED from API | Replace with current model from sync — prefix stripping wont help |
| ERROR: HTTP 402 | Credit exhausted (paid model/router) | Fund wallet or switch to confirmed-free alternative |
| ERROR: HTTP 429 | Rate limited | Wait, model will recover |
| ERROR: HTTP 503 | Service unavailable | Wait, service will recover |
| EXCEPTION | Python crash (NoneType, etc.) | Usually concurrent gateway overload |
| TIMEOUT | No response in 25s | Gateway overload or model down |

## Critical Patterns

### 5× HTTP 404 on non-prefixed models = Models Removed from API
NOT the `kilo/` prefix bug. If exact model IDs return 404, they're gone from the free tier. Run `kilocode_model_list` to get current models and replace them in config.

### 3× HTTP 402 on kilo-auto/* = Router Credit Exhaustion
kilo-auto routers need credits or wallet funding. If all routers return 402, the auto-routing layer is dead. Switch to `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` (typically still works) as stopgap.

### 3× BAD_RESPONSE from Nemotron ultra/super = Gateway Issue
Models respond but return garbage. Likely Nemotron cluster load or routing problem. Fall back to nano-omni until resolved.

### Only 1 model healthy = Fleet Critical
If ≤2/15 models OK, this is a DEGRADATION event requiring a report to Brian with specific failure categories and remediation options.

### 0/15 OK with Mixed Error Types = Complete Gateway Outage
When ALL models fail simultaneously with 3+ distinct error types (HTTP 404 across minimax/tencent/kwaipilot, HTTP 402 on all kilo-auto routers, EXCEPTION on cohere/dots-studio/kilo-auto-free), this is NOT individual model failures — it is a **gateway-level outage**. Individual models do not vanish from 5+ providers at once; routers do not all lose credits simultaneously; NoneType errors are not model-specific bugs.

**Diagnostic signal:** Multiple error types spanning 3+ unrelated providers + routers all failing within the same 60-second test window.

**Action when detected:**
1. Check gateway connectivity directly: `curl -s https://api.kilo.ai/api/gateway/chat/completions -H "Authorization: Bearer $KILOCODE_API_KEY" -d '{"model":"nvidia/nemotron-3-super-120b-a12b:free","messages":[{"role":"user","content":"ping"}],"max_tokens":5}'`
2. Check the Sonic health endpoint responds (cron may not inherit env; verify llama-server :11439)
3. Check if the KiloCode account itself has outstanding issues (credit exhaustion, account suspension)
4. Document in `references/model-health-outage-diagnosis.md`
5. Do NOT waste time debugging individual model configurations — the failure is upstream

**This occurred twice on 2026-09-17** (05:04 CT and 23:01 CT). Both recovered between checks, but pattern suggests chronic gateway instability.

**Escalation:** 0/15 OK is MORE critical than 1/15 OK — a single working model provides a fallback path. Zero models means ALL cron jobs requiring LLM calls are dead. Escalate immediately rather than waiting for next scheduled check.

## AnythingLLM DB Path (IMPORTANT)
The DB is at `/home/successbrian/anything-llm/server/storage/anythingllm.db` (~95MB). NOT `/home/successbrian/anything-llm/storage/anythingllm.db` (0 bytes stub). All SQLite push scripts must use server/storage/.

## Health Endpoint Pitfall
After restart, `/api/health` may return SPA HTML (not JSON) for 30-60s. Wait and retry rather than restarting the service again.

## When to Report to Brian
Report when:
- ≤2/15 models OK (critical fleet degradation)
- New failure type not seen before (e.g., first 402 on routers)
- Previously-OK model now 404 (model churn)
- Gateway returns consistent BAD_RESPONSE (cluster issue)
- **0/15 OK — complete gateway outage (IMMEDIATE escalation)**

If all models OK or status unchanged from last run: no report needed.

## Recommended Fallback Chain (when primary fails)
```
nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free (last resort, slow)
→ nvidia/nemotron-3-super-120b-a12b:free (if healthy)
→ nvidia/nemotron-3-ultra-550b-a55b:free (if healthy, best reasoning)
```
Always verify current health before depending on a model. Models appear and disappear from free tiers without notice.