---
name: kilocode-model-health-check
description: Monitor KiloCode gateway model health and degradation.
version: 1.0.0
category: devops
tags: [kilocode, models, health, monitoring, gateway]
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# kilocode-model-health-check

Monitor the health of free models available through the KiloCode gateway, which powers the Hermes agent fleet's LLM inference. Detects degradation patterns and provides actionable insights for maintaining reliable AI workflows.

## Trigger
Use when performing routine LLM infrastructure health checks (e.g., every 6 hours via cron, pre-deployment verification, or investigating AI workflow failures). This skill provides standardized checks for the KiloCode gateway model ecosystem.

## Script Location
`/home/agents/workspace/scripts/model-health-check.py` — Runs via cron: `0 6,12,18 * * *` (every 6 hours)

## What It Checks
The checked-in script tests 15 hard-coded free models for availability and responsiveness by sending a "PING" prompt and expecting a "PING" response via the KiloCode API gateway. It does **not** dynamically probe every model in the current catalog.

For an independent, current verification, use the live catalog itself rather than a cached sync artifact:

1. GET `https://kilo.ai/api/gateway/models` and record both the local UTC observation time and the response `Date` header. Treat that as the catalog snapshot timestamp.
2. Filter on the API's current `isFree: true` flag, then require text input and text output for the text/chat set. Count total catalog entries, free entries, literal `:free` IDs, routers/other free IDs, and free Gemini entries separately.
3. Search the full catalog for an exact model ID before probing it. Catalog absence plus a direct HTTP 404 is evidence that the exact ID is gone; a similarly named paid ID does not preserve the free tier.
4. POST a tiny deterministic prompt to every current free text/chat ID at `https://kilo.ai/api/gateway/chat/completions`. A read-only audit needs no credential changes and can use the gateway's anonymous/system free capacity.
5. Classify the outer HTTP status and response body separately:
   - `OK`: HTTP 200 with nonempty assistant `content`.
   - `REASONING_ONLY`: HTTP 200 with empty/missing `content` but nonempty reasoning.
   - `BAD_RESPONSE`: HTTP 200 with empty output or an embedded upstream error (for example, an inner 502).
   - `RATE_LIMITED`: HTTP 429. Inspect `metadata.limit_source`, `is_byok`, provider, and reset time to distinguish provider-account/shared-pool capacity from removal.
   - `AUTH_REQUIRED`: HTTP 401/403.
   - `NOT_FOUND`: HTTP 404.
   - `TIMEOUT`/`EXCEPTION`: transport or parser failure.
6. Retry a rate-limited or overloaded model once after a short delay. Report the first-sweep categories and retry evidence separately; transient recovery does not erase the initial degradation, and a repeated 429 is not catalog removal.
7. Report catalog presence, live response, and account/capacity state as three distinct conclusions. Never infer model removal from a 429, and never call an HTTP 200 healthy without usable final content.

See `references/model-health-check-20260909.md` for a worked current-catalog verification and provider-limit interpretation.

## Expected Output (Healthy State)
- Multiple models showing `OK` status with reasonable latency (<2000ms)
- Summary showing `OK: X/Y` where X is reasonably high (typically 8+ out of 15+ models)
- Recommendations showing available models in each tier (reasoning, coding, fast, router)
- No widespread authentication or availability errors

## Degradation Indicators
### Critical Patterns Requiring Immediate Attention:\n- `OK: 1/Y` or very low operational count (≤3/15) indicating widespread model issues\n- Multiple models showing `BAD_RESPONSE` (empty or malformed responses)\n- Multiple models showing `EXCEPTION` (often `'NoneType' object has no attribute 'strip'` indicating parsing issues)\n- Multiple `kilo-auto/*` models showing `ERROR` with `HTTP 401: PAID_MODEL_AUTH_REQUIRED` (unexpected shift to paid models)\n- Models showing `ERROR` with `HTTP 404` (model not found/unavailable)\n- Models showing `RATE_LIMITED` (daily quota exhausted, suggesting quota misconfiguration)\n- **Delta degradation**: Any model that was previously in a good state (OK or RATE_LIMITED) now showing a bad state (BAD_RESPONSE, EXCEPTION, ERROR, TIMEOUT, or UNAVAILABLE)\n\n### Specific Failure Patterns Observed (Sep 3, 2026):\n- Primary fallback `nemotron-3-ultra-550b-a55b:free` → BAD_RESPONSE\n- Active default `nemotron-3-super-120b-a12b:free` → BAD_RESPONSE  \n- All `kilo-auto/*` models → 401 PAID_MODEL_AUTH_REQUIRED (unexpected shift to paid)\n- `tencent/hy3:free` → 404 Model unavailable\n- `thinkingmachines/inkling:free` → RATE_LIMITED (daily limit)\n- Only `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free` remained fully operational\n\n### Delta Degradation Detection (Added Sep 2026):\n- Compare current model health status with the immediately preceding report, not an assumed sidecar file. The reliable source is the latest prior `model-health-*.json` document in the `sbos-tools-services` AnythingLLM workspace; `/home/agents/workspace/config/model-health-previous.json` may be stale or may not be rotated by every invocation.\n- Compare per-model status using the same state vocabulary as the checker: `OK` and `RATE_LIMITED` are the prior good states; `BAD_RESPONSE`, `EXCEPTION`, `ERROR`, `TIMEOUT`, and `UNAVAILABLE` are bad states. Report degradation, improvement, and unchanged counts separately.\n- Treat `EXCEPTION` caused by a missing/null `message.content` as a **checker/parser failure** until the raw response is inspected. It is not by itself evidence that the model or provider went down.\n- Keep catalog presence, live response, and account/capacity state as separate conclusions. A hard-coded probe list can contain removed IDs; HTTP 404 for an obsolete ID is not proof that the current free catalog is down.\n- Push the current report to AnythingLLM before deciding whether to notify Brian, then verify both the `workspace_documents` row and the copied JSON file. A successful report write is a log artifact, not a user-facing delta.\n- Delivery remains report-by-exception: if there is no new degradation (new failure, new fallback trigger, or new provider down), respond with exactly `[SILENT]`.

## Immediate Actions When Degradation Detected

### Reliable Delta Workflow (Sep 11, 2026)

1. Copy the current `model-health.json` to a temporary baseline immediately before running the checker. Use it only if the copy was made immediately before this run and its timestamp/provenance is verified; otherwise use the latest prior `model-health-*.json` document in the `sbos-tools-services` AnythingLLM workspace.
2. Compare exact model IDs and status strings. `OK` → any non-`OK` is a degradation; non-`OK` → non-`OK` is unchanged; non-`OK` → `OK` is an improvement. A newly absent tier recommendation or newly selected fallback is also a delta.
3. Treat null-content `EXCEPTION` results as checker/parser failures until the raw HTTP response is inspected; do not infer a provider outage from that exception alone.
4. Push the fresh report to AnythingLLM, then verify both the `workspace_documents` row and copied JSON file before deciding whether to notify Brian.

See `references/delta-reporting-and-anythingllm-push.md` for the reusable comparison and verification recipe.

### Operational checks (do not escalate billing)
1. If the checker cannot obtain a KiloCode key, treat it as a local configuration failure and use the profile's credential fallback; do not turn it into a user-facing funding alert.
2. Never ask Brian to fund or manage the InstantlyClaw-owned DeepSeek key. On DeepSeek auth/401/402 failures, use the configured free fallback silently.
3. Separate signal classes before acting: 401/403 = auth or capacity; 404 = exact model ID absent or obsolete; 429 = rate limiting; HTTP 200 with empty content = bad response; null-content EXCEPTION = checker/parser failure until the raw response proves otherwise.
4. Compare against the latest prior `model-health-*.json` document in `sbos-tools-services`; do not trust the local `model-health-previous.json` sidecar, which can be stale or fail to rotate.
5. Push the fresh report to AnythingLLM and verify both the `workspace_documents` row and the copied JSON file before making the delivery decision.
6. Delivery is delta-only: notify only for a new GOOD→BAD transition, a newly triggered fallback, or a newly down provider. A low or unhealthy but unchanged state is a log artifact and remains `[SILENT]`.\n## Recovery Signs\n- Return to `OK: 8+/15+` models operational\n- Reduction in BAD_RESPONSE, EXCEPTION, and ERROR rates\n- Restoration of normal latency patterns (<1500ms for most models)\n- Availability of multiple models in each tier for proper fallback chains\n- Consistent successful PING/PONG exchanges across model types\n- **For delta degradation**: No models showing transition from GOOD to BAD state since last check

## Verification Queries
After running the health check, validate results with:
```bash
# Check operational model count from latest run
grep -A 20 "MODEL HEALTH SUMMARY" /home/agents/workspace/config/model-health.json | grep "OK:"

# Review specific failure patterns
grep "BAD_RESPONSE\|EXCEPTION\|ERROR" /home/agents/workspace/config/model-health.json | head -10

# Check latency of operational models
grep '"OK"' /home/agents/workspace/config/model-health.json | grep '"latency_ms"' | head -5
```

## Escalation Guidance\n**Priority 1 (Immediate Brian notification)**: \n- Operational count drops to ≤3/15 models\n- Primary AND secondary fallback models both failing\n- Widespread 401/404 errors across model types\n- **Delta degradation**: Multiple models transitioning from GOOD to BAD state since last check\n\n**Priority 2 (Update/Question)**:\n- Operational count 4-7/15 models\n- Isolated model failures in specific tiers\n- Rate limiting affecting non-critical models\n- **Delta degradation**: Single model transitioning from GOOD to BAD state since last check\n\n**Priority 3 (Informational)**:\n- Single model showing transient issues\n- Minor latency increases (<500ms change)\n- Quarterly model list changes expected\n- **Delta degradation**: No models showing state transition since last check (normal operation)

## Prevention & Best Practices
- Implement circuit breaker patterns in workflows to detect and avoid failing models
- Maintain registry of known-good models with fallback priorities
- Regularly audit model pricing/status changes to catch shifts early
- Consider diversifying across multiple LLM providers beyond KiloCode
- Document model-specific strengths/weaknesses for task-appropriate routing

## Related Skills
- `kilocode-model-selector` — Unified KiloCode gateway model selector
- `hermes-health-check` — Standardized Hermes ecosystem health checks
- `ecosystem-monitoring` — Perform ecosystem health checks and push to Redis

## References
- `references/model-health-check-20260903.md` — Sep 3, 2026 detailed health check results (1/15 OK, UNCHANGED from Sep 2, delta-only [SILENT])
- `references/model-health-check-20260907.md` — Sep 7, 2026 health check results (1/15 OK, DELTA: OK count 2→1, error count 11→13, [SILENT] delta reported)
- `references/model-health-check-20260908.md` — Sep 8, 2026 health check results (1/15 OK, DELTA: nano-omni OK→BAD_RESPONSE, kilo-auto BAD_RESPONSE→OK, [SILENT] delta reported)
- `references/model-health-check-20260920.md` — Sep 20, 2026 health check results (2/15 OK, DELTA: kilo-auto/free EXCEPTION→OK improvement only, zero GOOD→BAD transitions, [SILENT])
- `references/delta-reporting-and-anythingllm-push.md` — Reliable prior-report selection, parser-failure classification, AnythingLLM push verification, and [SILENT] delivery.")