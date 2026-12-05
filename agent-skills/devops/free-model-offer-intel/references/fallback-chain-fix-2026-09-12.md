---
name: free-model-fallback-chain-fix-2026-09-12
description: Free model fallback chain now distributes across 12 Kilo models, not bottlenecked on kilo-auto/free.
version: 1.0.0
author: Altair
license: MIT
tags: [llm-routing, fallback, kilo, infrastructure]
---
# Free Model Fallback Chain Fix — Sep 12 2026

## Problem
All 553/592 cron jobs were hardcoded to `kilo-auto/free`, creating a single-gateway bottleneck.

## Root Cause
`free_fallback_refresh.py` populated fallback chain with every Kilo free model, but the chain was all-kilo-auto/free due to how `rank_kilo()` ordered them.

## Fix Applied
- Updated `build_fallback_entries()` in `/home/successbrian/scripts/free_fallback_refresh.py`
- Chain now: `kilo-auto/free` (first per standing order) → 11 other Kilo free models
- Total: 12 unique Kilo free models distributed across the fleet

## Verification
- Catalog updated: `/home/successbrian/.hermes/shared/llm_fallback_catalog.json`
- Selector compat: `/home/agents/workspace/config/kilocode-gateway.json`
- All 44 profiles updated with split chain
- Ad-hoc verification: `/tmp/hermes-verify-fallback-chain.py` passed all 5 checks

## Current State
- DeepSeek: UNAVAILABLE (is_available=false, negative balance)
- Groq: UNAVAILABLE (Cloudflare 403 1010 on completions)
- Kilo: 12 free models active as fallback chain

## Expiry
- Next verification: 2026-09-13 (24h cadence)
- Catalog refresh: every 30 min via cron