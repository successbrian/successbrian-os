---
name: inference-backend-optimization
description: "Use when running huddle scripts with Ollama. CPU slow cron."
tags: [monitoring, llm, huddle, inference, performance]
category: monitoring
---

> **⚠ SONIC-ONLY — DeepSeek cloud removed (Brian's ruling, 2026-12-05):** The DeepSeek cloud API is no longer part of this ecosystem. Sonic (qwen-a3b on the local llama-server) is the base model for every agent; there are NO cloud fallback lanes. Any DeepSeek-cloud instructions, balance checks, API-key handling, or provider/fallback chains in the material below are RETIRED — do not follow them. Local DeepSeek-derived models (Einstein/REAP via Colibri, local DeepSeek-R1) are local fleet models and are unaffected.

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# inference-backend-optimization

**Trigger:** Use when running huddle scripts with Ollama LLM inference.

**One-line behavior:** CPU-only Ollama inference (~30s+/call) is too slow for multi-round multi-VP huddle deliberation; prefer GPU acceleration, API backends (Gemini), or reduced scale for cron execution.

## Overview

The auto-huddle deliberation engine (auto_huddle.py) coordinates responses from multiple VP personas via an LLM backend (Gemini → Ollama fallback; DeepSeek removed 2026-12-05). When running on CPU-only Ollama inference, token generation is significantly slower than GPU-accelerated or free-tier API backends.

## Timing Characteristics (Sep 2026 Environment)

- **qwen2.5:1.5b** on CPU-only Ollama: ~30+ seconds per token generation call
- Multi-round, multi-VP deliberation (9 VPs × 3 rounds + voting + synthesis) requires 30+ generation calls
- **Total runtime on CPU-only: 15+ minutes** — exceeds typical cron timeouts (5-10 min)
- **GPU-accelerated or API backends** (Gemini) complete the same cycle in under 2 minutes

## Cron Execution Guidance

When scheduling or running auto_huddle.py in cron:

1. **Prefer Sonic** (local) — the base model. (Was: API backends (Gemini/DeepSeek); DeepSeek cloud removed 2026-12-05.)
2. **If using Ollama locally:**
   - Use GPU acceleration (`ollama serve` with CUDA/VRAM)
   - OR reduce scale: fewer VPs, fewer rounds, or pre-generated responses
   - OR accept longer timeout windows (≥ 15 min)
3. **Mode-aware scheduling:** night-strategic and weekly-council modes have the most rounds/voting and are most susceptible to timeout
4. **Monitor first run:** The initial execution in a new environment should use a generous timeout (180s minimum) and watch for Ollama response delays

## Verification

After running auto_huddle.py, check stdout for "[Gemini]" or "[Ollama]" prefix lines indicating which backend was used. If Ollama is the active backend and the process times out before delivering the Redis digest, reduce scale or switch backends.

## Pitfalls

- Assuming Ollama local inference has similar performance to API backends — it does not on CPU
- Scheduling multi-round huddle modes (night-strategic, weekly-council) without verifying inference backend capacity
- Not checking which LLM backend is active before setting timeout expectations

## Related

- auto_huddle.py — the script that this skill documents
- (Removed skill) deepseek-standing-order — retired with the DeepSeek cloud lane, 2026-12-05
- llm-configuration-verification — verify LLM configs use current endpoints across profiles