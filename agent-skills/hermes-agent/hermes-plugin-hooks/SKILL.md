---
name: hermes-plugin-hooks
title: Hermes Plugin Hook Development & Integration
description: Build and integrate Hermes plugins with lifecycle hooks.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hermes Plugin Hooks — Development & Integration Patterns

Use this skill whenever building, extending, debugging, or integrating Hermes Agent plugins that register lifecycle hooks (`on_session_start`, `on_session_end`, `pre_llm_call`, `pre_tool_call`, `post_tool_call`, and others via `ctx.register_hook`).

## Hook Registration

Hooks are registered inside `register(ctx)` using `ctx.register_hook(hook_name, callback)`:

```python
def register(ctx):
    ctx.register_hook("on_session_start", on_session_start)
    ctx.register_hook("on_session_end", on_session_end)
    ctx.register_hook("pre_llm_call", pre_llm_call)
    ctx.register_hook("pre_tool_call", pre_tool_call)
    ctx.register_hook("post_tool_call", post_tool_call)
```

**Critical:** `ctx.manifest.provides_hooks` is informational only — it does NOT register hooks. The plugin YAML `hooks:` list declares intent but does NOT wire callbacks. Callbacks MUST be registered in `register()` via `ctx.register_hook()`. Plugins without `register(ctx)` fail silently with "no register() function."

**Plugin activation:** Plugins only fire when listed in `plugins.enabled` in `config.yaml`. Edit `config.yaml` → `plugins:` → `enabled:` list, then restart Hermes.

## Hook Signatures & Firing Points

### on_session_start
Fires once per new session (CLI start, gateway session creation). NOT on continuation turns or /new within a session.

```python
def on_session_start(session_id: str, model: str, platform: str, **kwargs):
```

**Source:** `agent/conversation_loop.py:570` (via `hermes_cli.lifecycle.invoke_hook`)

Use for: initializing session-scoped state, warming caches, announcing policy active.

### on_session_end
**⚠️ CRITICAL:** Fires at the end of EVERY `run_conversation()` call — which is once per user turn in multi-turn CLI sessions. **This is NOT a true session boundary.** It fires on every turn, including normal back-and-forth.

```python
def on_session_end(session_id: str, task_id: str, turn_id: str, completed: bool,
                   failed: bool, interrupted: bool, turn_exit_reason: str,
                   model: str, platform: str, **kwargs):
```

**Source:** `agent/turn_finalizer.py:737`

**PITFALL:** Any database writes (agent_dreams, second_brain, knowledge_bridge inserts) must be gated on real session-end conditions. The core itself acknowledges this at `turn_finalizer.py:726-731`: "Memory provider on_session_end() + shutdown_all() are NOT called here — run_conversation() is called once per user message in multi-turn sessions."

Use for: cleanup that can happen per-turn (audit logging), but NOT per-turn DB writes.

### pre_llm_call
Fires once per turn, BEFORE the tool-calling loop begins. The **only hook whose return value is used** — it can inject context into the current turn's user message.

```python
def pre_llm_call(session_id: str, user_message: str, conversation_history: list,
                 is_first_turn: bool, model: str, platform: str, **kwargs):
    # Return {"context": "..."} to inject into the user message
    # Return a plain string (equivalent)
    # Return None for no injection
```

**Source:** `agent/turn_context.py:1055` (via `hermes_cli.lifecycle.invoke_hook`)

**Key behaviors:**
- Context is injected into the **user message**, NEVER the system prompt — preserves prompt cache prefix for token savings
- All injected context is ephemeral — not persisted to session DB
- When multiple plugins return context, outputs are joined with double newlines in alphabetical directory order
- Oversized context is auto-spilled to disk via `hook_output_spill` (config: `hooks.output_spill.max_chars`, default 10K) — replaced with preview placeholder
- **Use `user_message` to filter context by prompt relevance** — do NOT inject full DB dumps (e.g., all 1420 active goals). Pre-filter by keyword/tag match against `user_message` to keep payload under spill threshold and context relevant.
- `is_first_turn=True` on first turn of a new session — use for one-shot initialization vs per-turn re-fetching

### pre_tool_call
Fires before each tool execution. Can **block** or **approve** tool calls.

Return values:
- `{"action": "block", "message": "Reason"}` — vetoes the tool call entirely
- `{"action": "approve", "message": "Reason", "rule_key": "optional"}` — escalates to human approval gate
- `None` or non-dict returns are ignored (observer-only)

**Source:** `hermes_cli/plugins.py:2120` (`_get_pre_tool_call_directive_details`) → called via `resolve_pre_tool_block`

Use for: write-blocking (e.g., SBOS enforcement blocking .md writes to home dirs), rate limiting, security restrictions, approval workflows.

### post_tool_call
Fires after each tool execution. Observer-only — return values are ignored.

```python
def post_tool_call(tool_name: str, args: dict, result: Any, status: str,
                   error_type: str, error_message: str, duration_ms: int,
                   task_id: str, session_id: str, turn_id: str, **kwargs):
```

**Source:** `model_tools.py:1045` (`_emit_post_tool_call_hook`), with `has_hook("post_tool_call")` gate for cheap no-op when no listener registered.

Use for: logging, metrics, learning capture (e.g., tool usage patterns for dream generation).

### Other hooks (informational)
- `post_llm_call` — after tool loop completes, per turn. Observer only.
- `transform_llm_output` — after tool loop, first non-empty string transform wins.
- `subagent_start` / `subagent_stop` — for delegated agent lifecycle.

## Invoke Hook API

```python
from hermes_cli.lifecycle import invoke_hook
results = invoke_hook("hook_name", key1=val1, key2=val2)
# Returns list of non-None return values from callbacks
# Each callback wrapped in try/except — one failure doesn't break others
```

Or via plugin manager:
```python
from hermes_cli.plugins import get_plugin_manager
results = get_plugin_manager().invoke_hook("hook_name", **kwargs)
```

**Return value semantics:** `invoke_hook` returns a list of non-None callback results. For `pre_llm_call`, these are `{"context": "..."}` dicts or strings that get concatenated into the user message. For all other hooks, return values are generally ignored (except `pre_tool_call` which processes block/approve directives).

## Context Spill Mechanism

Large `pre_llm_call` context outputs are automatically spilled to disk to prevent prompt inflation:
- Config: `hooks.output_spill.max_chars` (default 10,000), `preview_head` (500), `preview_tail` (500)
- Spill files grouped by session ID in `HERMES_HOME/hook_outputs/`
- When spilling occurs, model sees preview text + path, can `read_file` or `terminal` to access full content
- Always pre-filter injected context to stay under threshold — spilling adds disk I/O and uses preview instead of full text

**Source:** `tools/hook_output_spill.py` (Hermes core, ported from openai/codex PR #21069)

## SBOS Integration Pattern (Case Study)

The `altair-sbos-deep-integration` + `sbos-write-enforcement` plugins demonstrate the full integration pattern:

1. **Write enforcement** via `pre_tool_call` — returns `{"action": "block", "message": "SBOS ENFORCEMENT: ..."}` for disallowed .md writes
2. **Context injection** via `pre_llm_call` — pull relevant data from Postgres (goals, initiatives), inject as LLM context
3. **Session bookends** via `on_session_start` (init state) + `on_session_end` (write dreams/learnings/KB)
4. **Delegation** via `pre_tool_call` chaining — one plugin delegates enforcement to another

**Lessons learned from deployment:**
- All DB write-back operations in hooks must have try/except — hook failures are caught and logged but never crash the agent
- `public.goals` and `public.initiatives` live in `ecosystem_central` DB (NOT `altair` DB) — verify DB connection targets
- `public.agent_dreams` uses `category` + `title` fields (no `dream_type` column) — check schema before INSERT
- Hook callbacks receive `**kwargs` from `invoke_hook` — but explicit named params in the signature are passed positionally; use them!
- Pull only prompt-relevant data in `pre_llm_call` — the `user_message` parameter is available for filtering; dumping all 1420 goals exceeds spill threshold and creates noise

## Common Pitfalls

1. **on_session_end fires every turn** — gate DB writes on completion/interrupted/failed flags, not just fire-and-forget
2. **pre_llm_call injects into user message, not system prompt** — if you need model instructions, put them in context text, not system prompt mutation
3. **Plugin YAML hooks list ≠ registration** — YAML declares hooks but `register()` must wire them via `ctx.register_hook()`
4. **Plugin not in config.yaml plugins.enabled** — hooks silently don't fire if plugin isn't enabled
5. **No register(ctx) function** — plugin fails silently, "no register() function"
6. **No try/except in hooks** — hook exceptions are caught by core, but errors are only logged at WARNING level; your writes/updates may silently fail
7. **Forgetting to restart Hermes after config.yaml changes** — plugin enablement requires restart/reload
8. **Ignoring user_message in pre_llm_call** — should filter by prompt relevance; injecting unfiltered DB dumps wastes context and triggers spill
9. **Caching across turns in on_session_start state** — module-level state persists across turns within a session; set fetch flags correctly to avoid re-querying or missing updates
10. **PostgreSQL connection per hook** — `terminal()` for psql in hooks works but adds latency; consider connection pooling for frequent hook fires
