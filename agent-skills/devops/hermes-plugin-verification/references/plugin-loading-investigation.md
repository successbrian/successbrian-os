# Plugin Loading Investigation — 2026-09-19

Specific file/line references from investigating the Hermes plugin loader and the altair/SBOS integration plugin attempts.

## Altair Plugin Assessment

### sbos-write-enforcement (~/.hermes/profiles/altair/plugins/sbos-write-enforcement/)
- Has: plugin.yaml, __init__.py, README.md
- Missing: register(ctx) function in __init__.py
- __init__.py defines pre_tool_call() (line 90), on_session_start() (line 100), on_session_end() (line 106) as module-level functions — none are ever registered via ctx.register_hook()
- Plugin will load with error "no register() function" at plugins.py:1793-1794
- The hooks: field in plugin.yaml (line 6-8) is informational metadata only

### altair-sbos-deep-integration (~/.hermes/profiles/altair/plugins/altair-sbos-deep-integration/)
- Has: plugin.yaml only
- Missing: __init__.py entirely
- Plugin will fail at plugins.py:1862 with FileNotFoundError: No __init__.py in ...
- Manifest lists 5 hooks but this is metadata only

## Key File/Line References

### Plugin Discovery & Loading (hermes_cli/plugins.py)
- VALID_HOOKS constant: line 135-215
- PluginContext.register_hook(): line 1177-1192
- PluginManager._load_plugin(): line 1767-1849
- getattr(module, "register", None) check: line 1791
- Error when no register(): line 1793-1794
- discover_and_load() idempotency: line 1298-1334
- User plugin opt-in gate (plugins.enabled): line 1473-1488
- _parse_manifest() including provides_hooks: line 1582-1671
- provides_hooks stored at: line 1661
- invoke_hook() (PluginManager): line 1911-1946
- _load_directory_module() (requires __init__.py): line 1851-1887
- Module-level invoke_hook(): line 2068-2073
- _ensure_plugins_discovered(): line 2349-2356

### Hook Call Sites
- on_session_start: agent/conversation_loop.py:565-577
- on_session_end (best-effort): cli.py:1298-1318
- on_session_end (normal close): cli.py:17826-17834
- pre_tool_call/post_tool_call: model_tools.py:1071-1076, 1401-1404
- pre_tool_call (with middleware_trace): agent/turn_context.py:1054-1055
- Lifecycle generic: run_agent.py:2846, tui_gateway/server.py:486-494,704-706

### Lifecycle Dispatch
- hermes_cli/lifecycle.py:invoke_hook(): line 11-22
- hermes_cli/lifecycle.py:has_hook(): line 25-37
- hermes_cli/lifecycle.py:finalize_session(): line 40-63

### Reference Test Pattern
- tests/test_transform_llm_output_hook.py: E2E test pattern using temp HERMES_HOME + PluginManager

### Working Plugin Examples
- plugins/disk-cleanup/__init__.py: register(ctx) at line 309, hooks at lines 310-311
- plugins/google_meet/__init__.py: register(ctx) at line 65, ctx.register_hook at line 103
- plugins/security-guidance/__init__.py: register(ctx) at line 257, hooks at lines 258-259

### AGENTS.md Plugin Documentation
- Plugin loading chain description: line 741-759
- Discovery timing pitfall: line 756-759
