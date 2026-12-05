---
name: llm-fallback-provider-monitor
description: Monitors fallback providers, removes problematic models.
version: 1.0.0
author: Altair
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# LLM Fallback Provider Monitor

Monitors fallback providers for issues such as OpenRouter rate limits on specific models, KiloCode gateway problems, and service configuration issues. Updates the fallback chain in the altair config.yaml to remove problematic models and add reliable alternatives. Also fixes common service configuration problems that prevent gateway startup.

## When to Use

Load when seeing repeated failures from fallback providers (e.g., 429 errors from OpenRouter minimax models via KiloCode gateway), or when gateway services fail to start due to missing log directories or duplicate process conflicts. Provides proactive resilience by keeping the fallback chain healthy and ensuring services can start properly.

## Core Functions

1. **Fallback Provider Health Check**: Monitors the KiloCode gateway for OpenRouter rate limits and other errors.
2. **Problematic Model Detection**: Identifies which models are returning 429 or other errors.
3. **Config Updates**: Modifies altair config.yaml fallback_providers to remove problematic models and add proven reliable alternatives.
4. **Service Fixes**: Fixes common gateway service configuration issues:
   - Creates missing log directories for Oliabo gateways
   - Adds service override files with --replace flags to prevent duplicate process errors
5. **Verification**: Checks that the updated fallback chain works and services are running properly.
6. **Logging**: Logs the changes and updates internal state.
7. **Report**: Reports to Brian if significant changes were made.

## Execution Flow

Monitor fallback provider health → Detect problematic models → Update config (removing problematic models, adding reliable alternatives) → Fix service configurations → Verify → Log → Report to Brian if successful

## Safety

- Dry run capability
- Configuration backup before changes
- Validation before applying
- Rate limiting to prevent excessive checks

## Related Skills

llm-failure-auto-fixer, free-llm-routing, free-model-offer-intel, model-routing, self-healing, fix-registry

## References

- references/sep04-2026-kilocode-openrouter-minimax-429.md: Session-specific detail on observing 429 errors for minimax models on OpenRouter via KiloCode gateway and the comprehensive fix applied.
- references/sep05-2026-deepseek-401-auth-failure.md: DeepSeek returning HTTP 401 (auth_failed) — not 402 balance issue. Free fallback chain verified working: kilo-auto/free ✅, nvidia/nemotron-3.5-lightning:free ✅, minimax/minimax-m3:free ✅, stepfun/step-3.7-flash:free ❌ 503. Watchdog script at /home/successbrian/.hermes/scripts/deepseek_balance_watchdog.py.