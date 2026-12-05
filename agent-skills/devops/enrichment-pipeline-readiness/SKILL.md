---
name: enrichment-pipeline-readiness
description: Enrichment pipeline readiness with dependency validation
version: 1.0.0
tags: [enrichment, monitoring, readiness, external-dependencies, vera, msv]
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Enrichment Pipeline Readiness Check

## Purpose
Performs a comprehensive health check of the enrichment pipeline, verifying both internal service health and external dependencies (API keys, balances, etc.) that can halt enrichment even when services appear healthy.

## When to Use
- Before assuming enrichment is working based on service status alone
- During pipeline troubleshooting when services are active but no processing occurs
- As a pre-flight check for enrichment-dependent workflows
- In monitoring scripts to distinguish service failures from external halts

## Components Checked

### 1. Internal Service Health
- vera_enricher.service - Main Vera enrichment worker
- enrichment-monolith.service - 5-minute enrichment cycle coordinator
- MSV workers and scrapers (msv-worker@*, verified-msv-scraper@*, msv-scraper@*, msv-firefox@*)
- Process verification via pgrep
- Task queue analysis for vera_enricher (distinguishes idle-by-design vs stuck)

### 2. External Dependencies
- **Sonic endpoint health** - Enrichment runs on the local model (no external funding source)
- **API key validity** - Checks if keys are present and not expired
- **Service availability** - Confirms external APIs are reachable
- **Rate limit status** - Checks if APIs are temporarily unavailable due to limits

## Detection Logic

### Service Health (Internal)
1. Uses systemctl is-active to check service status
2. For vera_enricher: checks pending vera_enrich tasks in people.tasks to distinguish "by design idle" from "stuck"
3. Verifies actual processes are running via pgrep
4. Delegates LLM failure detection to llm-failure-auto-fixer skill

### External Dependencies
1. **Sonic Health Check**:
   - Checks the local llama-server health endpoint
   - Flags if Sonic is unreachable
   - Provides clear halt reason when detected
2. **API Key Validation**:
   - Confirms required keys exist in credential stores
   - Validates key format (not empty, proper length)
3. **Endpoint Reachability**:
   - Tests basic connectivity to enrichment API endpoints
   - Checks for authentication/authorization errors

## Healthy Pipeline Indicators
✅ All enrichment services active
✅ vera_enricher has pending tasks OR is idle-by-design (no pending vera tasks)
✅ Sonic endpoint healthy
✅ API keys present and valid
✅ External endpoints reachable
✅ No active LLM provider failures

## Halt Conditions (Pipeline Not Processing)
🔴 **External Halt**: Sonic endpoint unreachable (services healthy but no local model)
🔴 **External Halt**: API keys missing/expired
🔴 **External Halt**: External API endpoints unreachable or rate-limited
🔴 **Internal Halt**: Services inactive/crashed (triggers auto-restart)
🔴 **Internal Halt**: vera_enricher stuck with pending tasks but not processing

## Auto-Restart Policy
- **Only restarts services** for internal health issues (service down, unresponsive)
- **Does NOT restart** for external dependency halts (balance issues, API key problems)
- **Logs external halts** with clear remediation guidance
- **Max 3 restart attempts** per service for internal issues before escalating

## Configuration
- Check interval: Every 5 minutes (cron one-shot with `--once`)
- (Removed 2026-12-05: DeepSeek balance warning/halt thresholds — the DeepSeek cloud lane no longer exists.)
- API key validation: Checks ~/.hermes/*/secrets/ and .credentials.env
- External timeout: 10 seconds for connectivity tests

## Implementation
The readiness check combines:
1. enrichment-service-monitor (internal service health)
2. Sonic health check
3. API key validation routines
4. External endpoint connectivity tests

## Known Issues & Fixes (Sep 2026)
- **DeepSeek balance halt**: Discovered Sep 5, 2026 - enrichment halted at -$0.35 balance despite services showing active
- **A2A hub security scanner**: Direct IP blocks - use hostname `a2a-hub` instead of 100.118.196.66
- **Balance check script location**: Primary at `/home/successbrian/.hermes/profiles/real-estate-lead/scripts/check-deepseek-balance.sh`
- **Cache copies**: Multiple profiles may have copies - always use the real-estate-lead version as canonical

## Integration
- Works with llm-failure-auto-fixer for LLM API failure detection
- Feeds metrics to enrichment-pipeline-diagnostics
- Triggers deeper diagnostics if automated recovery fails
- Provides clear halt reasons for runbooks and alerting

## Scripts
The readiness check can be run via:
- `/home/successbrian/.hermes/profiles/altair/skills/devops/enrichment-service-monitor/scripts/enrichment_service_monitor.py` (internal services only)
- Custom readiness wrappers that combine service + external checks

## Example Output
```
[HEALTHY] vera_enricher: active (idle-by-design, 0 pending vera tasks)
[HEALTHY] enrichment-monolith: active
[HEALTHY] msv-worker@1-3: active
[HEALTHY] External: Sonic healthy
[HEALTHY] External: API keys valid
[READY] Enrichment pipeline fully operational
```

```
[HEALTHY] vera_enricher: active (idle-by-design, 0 pending vera tasks)
[HEALTHY] enrichment-monolith: active
[HALT] External: Sonic unreachable
[ACTION REQUIRED] Restore the local Sonic endpoint
[PIPELINE HALTED] Enrichment stopped due to external funding issue
```