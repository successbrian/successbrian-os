---
name: plugin-hook-development
title: Hermes Plugin Hook Development
description: Hermes ctx.register_hook plugin patterns and payload limits.
version: 1.0.0
author: Altair
license: MIT
---

# Plugin Hook Development

Patterns for Hermes plugins that register lifecycle hooks via `ctx.register_hook()`.

## Hook Registration (MANDATORY)

Must use `ctx.register_hook(hook_name, callback)` inside `register(ctx)`.
`ctx.manifest.provides_hooks` is informational only — does NOT register hooks.

## pre_llm_call Signature (CRITICAL)

Core fires `pre_llm_call` with explicit params — `**kwargs` alone loses them: `session_id`, `user_message`, `conversation_history`, `is_first_turn`, `model`, `platform`. `user_message` is the current prompt — use it for filtering. Context is injected into USER message, NOT system prompt.

## pre_tool_call Return Values

Return `{"action": "block", ...}` to veto a tool call. First valid directive wins. Use `resolve_pre_tool_block()` from `hermes_cli.plugins`.

## on_session_end Fires EVERY TURN

Guard real writes: skip if session age < 30 seconds. Use a `session_ended` flag for idempotency.

## Payload Spill Threshold

`pre_llm_call` context exceeding 10,000 chars triggers `hook_output_spill`. Keep payloads under 10K.

## Common Pitfalls

- `**kwargs` in hooks → lose `user_message`, `model`, `is_first_turn`
- No session age guard → DB writes every turn
- `initiative_id != 15` filter needed (1261 stale goals in ecosystem_central)