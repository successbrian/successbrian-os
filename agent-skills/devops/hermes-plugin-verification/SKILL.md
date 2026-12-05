---
name: hermes-plugin-verification
description: Verify Hermes plugins load and hooks fire end-to-end.
version: 1.0.0
author: Altair
category: devops
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hermes Plugin Verification

When a Hermes plugin must be verified to actually load and fire hooks — after creating or modifying plugin files under `~/.hermes/plugins/` or `./.hermes/plugins/`.

## The Critical Loading Chain

A plugin will silently fail to load if ANY link in this chain is broken. Verify each one:

1. **`plugin.yaml` exists** — required manifest, parsed at `hermes_cli/plugins.py:1582`
2. **`__init__.py` exists** — `_load_directory_module()` raises `FileNotFoundError` at line 1862 if missing; plugin marked with error
3. **`register(ctx)` function exists** — loader does `getattr(module, "register", None)` at line 1791; if `None`, `loaded.error = "no register() function"` (line 1793-1794) — **plugin silently fails**
4. **`register(ctx)` calls `ctx.register_hook(hook_name, callback)`** — `provides_hooks` in `plugin.yaml` is **metadata only** (line 1661); it does NOT auto-register hooks
5. **Plugin name in `plugins.enabled` config** — user/project plugins are opt-in; checked at lines 1473-1488
6. **`discover_plugins()` has been called** — idempotent; runs as side-effect of importing `model_tools.py`, or explicitly

## Common Failure Modes

| Symptom | Cause | Fix |
|---------|-------|-----|
| Plugin shows `error: "no register() function"` | `__init__.py` exists but has no `register(ctx)` | Add `def register(ctx): ...` calling `ctx.register_hook(...)` |
| Plugin not in `hermes plugins list` at all | Missing `__init__.py` | Create `__init__.py` with `register(ctx)` |
| Plugin loads but hooks never fire | `hooks:` only in `plugin.yaml`, no `ctx.register_hook()` | Add `ctx.register_hook()` calls inside `register()` |
| Plugin works in test but not live | Not in `plugins.enabled` | Add name to `plugins.enabled` in config.yaml |

## Hook Signature Convention

Hooks invoked as `cb(**kwargs)` (plugins.py:1936). No signature validation. Typical kwargs by hook:

| Hook | Key kwargs |
|------|------------|
| `on_session_start` | `session_id`, `model`, `platform` (conversation_loop.py:570-575) |
| `on_session_end` | `session_id`, `task_id`, `completed`, `failed`, `interrupted` (cli.py) |
| `pre_tool_call` | `tool_name`, `args`, `session_id`, `task_id`, `tool_call_id`, `turn_id`, `api_request_id`, `middleware_trace` (plugins.py:2164-2174) |
| `post_tool_call` | Same as pre + `result`, `duration_ms` |
| `pre_llm_call` | `session_id`, `user_message`, `conversation_history`, `model`, `platform` |
| `pre_verify` | `session_id`, `platform`, `model`, `coding`, `attempt`, `final_response`, `changed_paths` |

Return values:
- `pre_tool_call`: `{"action": "block", "message": "..."}` or `{"action": "approve", ...}`
- `pre_verify`: `{"action": "continue", "message": "..."}` or `{"decision": "block", "reason": "..."}`
- Others: observer-only unless documented

## E2E Test Pattern

Use the canonical pattern from `tests/test_transform_llm_output_hook.py`:

1. Create temp `HERMES_HOME` with plugin dir (`plugin.yaml` + `__init__.py`)
2. `__init__.py` must define `def register(ctx):` calling `ctx.register_hook(hook_name, callback)`
3. Add plugin name to `config.yaml` → `plugins.enabled: [plugin-name]`
4. Monkeypatch `HERMES_HOME` env var
5. `mgr = PluginManager(); mgr.discover_and_load()`
6. `mgr.invoke_hook("hook_name", **kwargs)` → assert results

This proves: manifest parsing → module import → `register()` call → hook registration → hook invocation.

## Verification Commands

```bash
# Check if discovery found a plugin
HERMES_HOME=/path/to/home hermes -p <profile> plugins list 2>&1 | grep <plugin-name>

# Check for load errors
grep "Failed to load plugin\|no register\|plugin discovery complete" ~/.hermes/logs/agent.log | tail -20

# Force reload
python3 -c "from hermes_cli.plugins import get_plugin_manager; m = get_plugin_manager(); m.discover_and_load(force=True); print(m.list_plugins())"
```

## Hook Invocation Chain

```
lifecycle.py:invoke_hook(name, **kwargs)
  └─ observability.observe_lifecycle(name, **kwargs)
  └─ plugins.invoke_hook(name, **kwargs)
       └─ PluginManager.invoke_hook(name, **kwargs)
            └─ for each cb in self._hooks[name]:
                 try: cb(**kwargs)
                 except: log warning, continue
```

`discover_plugins()` must run before hooks fire. Importing `model_tools.py` triggers it; other paths call it explicitly (AGENTS.md:756-759).

## Plugin Manifests

`plugin.yaml`: `name`, `version`, `description` required; `author`, `requires_env`, `provides_tools`, `provides_hooks`, `kind` optional. `provides_hooks` is **purely informational** (line 1661) — never used for registration.

## Support Files

- `references/plugin-loading-investigation.md` — File/line references from a specific investigation into plugin loader internals
