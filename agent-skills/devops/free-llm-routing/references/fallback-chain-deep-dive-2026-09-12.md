# Fallback Chain Deep-Dive — Sep 12, 2026

A "the script passed" claim was stress-tested against live probes. Result: the
generated chain was *cosmetically* correct but the real fleet behavior had six
gaps. This file captures the evidence and the reusable verification recipe.

## Live probe of the 12-model Kilo fallback chain

Command: OpenAI-compatible POST to `https://kilo.ai/api/gateway/chat/completions`
per model, `{"messages":[{"role":"user","content":"Say OK"}],"max_tokens":5}`.

| Model | Result | Note |
|-------|--------|------|
| `kilo-auto/free` | OK ~1.1s | router, works |
| `openrouter/free` | OK ~0.8s | router, works |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | OK ~2.3s | works |
| `nvidia/nemotron-3.5-lightning:free` | OK ~0.7s | works |
| `poolside/laguna-s-2.1:free` | OK ~1.2s | works |
| `nex-agi/nex-n2.5-pro:free` | OK ~1.6s | works |
| `nex-agi/nex-n2.5-mini:free` | OK ~0.8s | works |
| `thinkingmachines/inkling-small:free` | HTTP 429 | rate-limited now |
| `poolside/laguna-xs-2.1:free` | HTTP 429 | rate-limited now |
| `inclusionai/ling-3.0-flash-vl:free` | `content: null` | reasoning-only |
| `inclusionai/ling-3.0-flash-sante:free` | `content: null` | reasoning-only |
| `inclusionai/ling-3.0-flash-fin:free` | `content: null` | reasoning-only |

### Reasoning-only `:free` models are BROKEN as agent fallbacks

The three `inclusionai/ling-3.0-flash-*:free` models return
`choices[0].message.content = null` and dump their text into
`message.reasoning` / `message.reasoning_details[].text`. An agent fallback
reads `content`; these hand back empty text. `free_fallback_refresh.py`'s
`probe_kilo()` already classifies this as `"reasoning_only"`, but
`build_fallback_entries()` STILL includes those models in the chain — the probe
result is computed then ignored.

Fix: filter `reasoning_only` and `rate_limited` out in `build_fallback_entries()`
(or `rank_kilo()`), not merely report them.

## The "479 enabled cron jobs still pinned" finding

The prior fix distributed `config.yaml` `fallback_providers`, but the REAL
bottleneck lives in the per-job `model:` override in `*/cron/jobs.json`.

```
total cron jobs:            600
enabled (non-paused):       521
  enabled + pinned kilo-auto/free:  479   <-- still hammering one model
  enabled + distributed :free model:  36
  enabled + no/other model:            6
paused + pinned (don't matter):       74
```

A job carrying `model: kilo-auto/free` + `provider: kilocode` BYPASSES the
config-level fallback chain. Distribution only kicks in AFTER kilo-auto/free
fails. To actually route cron jobs through a distributed chain you must rewrite
(or strip) each job's own `model`/`provider` field — a config.yaml edit alone
only affects interactive/gateway sessions and un-overridden jobs.

## The "DeepSeek funded but not used" finding

Live balance check: `is_available=true`, `total_balance=$49.31` (topped up,
no longer negative). But `~/.hermes/shared/llm_fallback_catalog.json` (written
00:09 that day) still said `deepseek.available=false`, and all 44 profiles had
`provider: kilocode` primary — ZERO on DeepSeek.

Root cause: `free_fallback_refresh.py` runs DAILY at 04:07, so a mid-day top-up
leaves the fleet on the wrong primary for up to ~24h. When DeepSeek is the
funded primary, check its balance BEFORE trusting the catalog's stale
`available:false`.

## fallback[0] == primary is a no-op

Log evidence (vera-a2a-poll):
```
Fallback skip: chain entry kilocode/kilo-auto/free resolves to the same
backend as the current one (https://kilo.ai/api/gateway)
```
When the primary is `kilo-auto/free` and the fallback list's FIRST entry is also
`kilo-auto/free`, that first hop is skipped as a duplicate — real fallback starts
at entry #2. Strip the primary model from its own fallback list.

## Paid auxiliary lane (spend leak)

Recurring log warning:
```
WARNING agent.auxiliary_client: PAID lane engaged for auxiliary task —
OpenRouter fallback model 'google/gemini-3.6-flash' is not a :free SKU and may
incur real spend.
```
Fix: `auxiliary.free_only: true` fleet-wide (and/or set
`auxiliary.openrouter_model` to a `:free` model).

## The 6 tickets filed (altair.issues)

| ID | Priority | Title |
|----|----------|-------|
| I-026 | T1 | DeepSeek funded ($49.31) but fleet NOT using it as primary |
| I-027 | T1 | 479 enabled cron jobs still pinned to kilo-auto/free |
| I-028 | T2 | 3 of 12 "free" models are reasoning-only (return null content) |
| I-029 | T3 | 2 of 12 fallback models currently rate-limited (429) |
| I-030 | T2 | Primary == fallback[0] — no protection for the #1 model |
| I-031 | T2 | Auxiliary client on PAID Gemini lane (violates free-only rule) |

## Resolution (same session)

I-026 **resolved** via the funded-DeepSeek auto-flip. Brian confirmed the standing
rule: **funded DeepSeek → primary, always.** Implemented as:

1. Immediate `free_fallback_refresh.py` run → 44/44 profiles flipped to
   `deepseek-v4-pro` primary (balance $47.59).
2. Added `*/30 * * * *` lightweight cron (no `--health`) so the DeepSeek-balance
   gate flips the primary within ~30 min of funding arriving OR going negative —
   instead of the old daily-only 04:07 lag. Verified idempotent (immediate re-run
   = `noop=44`). Daily `--health` pass retained for deep Kilo ranking.

I-027 through I-031 remain open (cron-job distribution, reasoning-only/429 model
pruning, fallback[0]≠primary, paid-auxiliary lane).

## Verification recipe (reusable)

"Passing a script" is NOT "working". Before reporting a fallback-chain fix as
done, run all of:

1. **Live completion probe** of every model in the chain (not just the catalog
   fetch). Reject any model returning `content:null` or HTTP 429.
2. **Count ENABLED (non-paused) cron jobs** carrying their own `model:` override
   — not just `config.yaml`. `state:paused` / `enabled:false` jobs don't matter.
3. **Assert fallback[0] != primary** (else the first fallback hop is a no-op).
4. **Check the paid-auxiliary lane** (`auxiliary.free_only`) for spend leaks.
5. **Check DeepSeek balance live** before trusting a stale `available:false` in
   the shared catalog.
