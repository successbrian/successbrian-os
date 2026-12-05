---
name: kilo-code-cli
description: Headless Kilo Code CLI for v11 project work via terminal.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Kilo Code CLI — Headless Delegation

Kilo Code CLI at `/usr/local/bin/kilo` (v7.1.9). Auth: Kilo Gateway oauth. Brian's v11 vibe coding tool — NOT for Hermes upgrades.

## Commands

- `kilo run [message..]` — Headless execution (BLOCKS, use background=true)
- `kilo run --continue` — Continue last session
- `kilo run --session <id>` — Continue specific session
- `kilo run --fork --continue` — Fork and continue
- `kilo serve --port 7331` — Persistent server
- `kilo acp --port 7332` — Agent Client Protocol server
- `kilo attach <url>` — Attach to running server
- `kilo session list|export|import` — Session management
- `kilo pr <number>` — Fetch PR, checkout, run
- `kilo agent list|create` — Agent management
- `kilo remote` — Remote session relay
- `kilo models` — List available models

## Patterns

1. Background project work: `terminal(background=true, notify_on_complete=true)` wrapping `kilo run "Task"`
2. Session continuation: `--session <id>` preserves context across runs
3. PR workflow: `kilo pr 42` — fetches, checks out, opens Kilo

## Important

- `kilo run` BLOCKS — never use with execute_code. Use `terminal(background=true)` only.
- Default model: `kilio/kilo-auto`. Check with `kilo models`.
- **Brian: NO Anthropic/Claude** — use Kilo Gateway non-Anthropic models only.

## Non-Anthropic Models Available (kilo models)

- `kilo/kilo-auto/balanced|efficient|free|frontier|small` — auto-routing
- `kilo/google/gemini-*` — Gemini 2.5/3.x flash, pro
- `kilo/meta-llama/llama-*` — Llama 3.1/3.2/3.3/4.x
- `kilo/mistralai/*` — Mistral, Codestral, Devstral, Ministral
- `kilo/microsoft/phi-4` — Microsoft Phi-4
- `kilo/minimax/*` — MiniMax M1-M3
- `kilo/moonshotai/kimi-latest` — Kimi
- `kilo/x-ai/grok-latest` — Grok
- `kilo/openai/gpt-*` — GPT variants
- `kilo/cohere/*` — Command R/A
- `kilo/amazon/nova-*` — Nova models
- `kilo/bytedance-seed/*` — Seed models
- `kilo/aion-labs/*` — Aion models
- `kilo/anthracite-org/magnum-v4-72b` — Magnum

## :free Models (17 available via Kilo Gateway)

Use with `--model <model_id>`:

```
kilo/cohere/north-mini-code:free
kilo/dots-studio/dots-3-note-preview:free
kilo/inclusionai/ling-3.0-flash-fin:free
kilo/inclusionai/ling-3.0-flash-sante:free
kilo/inclusionai/ling-3.0-flash-vl:free
kilo/liquid/lfm-2.5-2.6b:free
kilo/nex-agi/nex-n2.5-mini:free
kilo/nex-agi/nex-n2.5-pro:free
kilo/nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free
kilo/nvidia/nemotron-3-super-120b-a12b:free
kilo/nvidia/nemotron-3-ultra-550b-a55b:free
kilo/nvidia/nemotron-3.5-content-safety:free
kilo/nvidia/nemotron-3.5-lightning:free
kilo/poolside/laguna-s-2.1:free
kilo/poolside/laguna-xs-2.1:free
kilo/stepfun/step-3.7-flash:free
kilo/thinkingmachines/inkling-small:free
```

**To use a specific free model:**
```bash
kilo run --model "kilo/nvidia/nemotron-3-ultra-550b-a55b:free" "Your task"
```

**For auto-free routing:**
```bash
kilo run --model "kilo/kilo-auto/free" "Your task"
```
- Project-aware: loads `.kilo/` config, LSP servers, `.git` context from working directory.
- NOT for Hermes upgrades.
