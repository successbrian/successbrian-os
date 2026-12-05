---
name: hermes-plugin-lifecycle
description: Debugging Hermes Agent plugin hooks that fail to fire.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hermes Plugin Lifecycle

How to write Hermes Agent plugins that actually fire their hooks.

## Core Contract

Every plugin needs `plugin.yaml` + `__init__.py` with `register(ctx)`.

### plugin.yaml
```yaml
name: my-plugin
version: "0.1.0"
description: "What it does"
hooks:
  - on_session_start
  - on_session_end
  - pre_llm_call
  - pre_tool_call
  - post_tool_call
```
Hooks list is **informational only**.

### __init__.py
```python
from hermes_cli.plugins import PluginContext

def register(ctx: PluginContext) -> None:
    ctx.register_hook("on_session_start", on_session_start)
    ctx.register_hook("on_session_end", on_session_end)
    ctx.register_hook("pre_llm_call", pre_llm_call)
```

**THIS IS THE ONLY WAY.** `ctx.manifest.provides_hooks` does NOT wire anything.

## Discovery

User/project plugins only load if name is in `plugins.enabled` config. `register()` must exist or plugin fails silently. VALID_HOOKS include: pre_tool_call, post_tool_call, pre_llm_call, post_llm_call, on_session_start, on_session_end, on_session_finalize, on_session_reset, pre_verify, pre_api_request, post_api_request, api_request_error, pre_gateway_dispatch, pre_approval_request, post_approval_response, subagent_start, subagent_stop, kanban_task_claimed/completed/blocked, transform_llm_output, transform_tool_result, transform_terminal_output.

## Pitfalls

**Using provides_hooks instead of register_hook:** Hooks declared in YAML but never fire. Fix: use `ctx.register_hook()` inside `register()`.

**Plugin not loading:** Check `plugins.enabled` in config.yaml. User plugins are opt-in only.

**Wrong DB for queries:** `public.goals` and `public.initiatives` live in `ecosystem_central`, NOT `altair` DB. `public.agent_dreams` in altair has NO `dream_type` column — use `category` + `title`.

## Verification

`python3 -c "import py_compile; py_compile.compile('/path/to/__init__.py', doraise=True)"`

## Reference Data

**Key code locations** (hermes_cli/plugins.py): VALID_HOOKS at lines 135-215; register_hook at 1177-1192; discover_and_load at 1473-1488; register() call in _load_plugin at 1791-1794; invoke_hook at 1911-1946; module-level invoke_hook at 2068-2073.

**Schema notes**: goals and initiatives live in ecosystem_central DB, NOT altair DB. agent_dreams (altair DB) has columns: id, agent, category, training_topic, title, content, key_findings, metadata, created_at — NO dream_type column. knowledge_bridge schema differs between DBs.

**VALID_HOOKS**: pre_tool_call, post_tool_call, transform_terminal_output, transform_tool_result, transform_llm_output, pre_llm_call, post_llm_call, pre_verify, pre_api_request, post_api_request, api_request_error, on_session_start, on_session_end, on_session_finalize, on_session_reset, subagent_start, subagent_stop, pre_gateway_dispatch, pre_approval_request, post_approval_response, kanban_task_claimed, kanban_task_completed, kanban_task_blocked.
