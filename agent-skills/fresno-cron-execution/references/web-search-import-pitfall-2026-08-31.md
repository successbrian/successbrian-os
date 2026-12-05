# web_search Tool Import Pitfall — Aug 31, 2026

## Symptom

When writing a standalone Python script to `/tmp/` and executing it via `terminal("python3 /tmp/script.py")` in cron mode, importing the Hermes `web_search` tool fails:

```python
from hermes_tools import web_search
# ModuleNotFoundError: No module named 'hermes_tools'
```

## Root Cause

The `hermes_tools` module bindings are only injected into the `execute_code` tool execution context. Standalone Python scripts executed via `terminal()` do not have access to these bindings.

## Impact

Any cron-mode script that attempts to use `web_search` via direct import will crash immediately. This affects:
- URL discovery for business/practice websites
- Lead discovery via search snippets
- Any automated web_search-dependent workflow in standalone scripts

## Workaround

Use `web_search` only within `execute_code` blocks, or use `curl`/`web_extract` directly in standalone scripts. The `web_search` TOOL itself works in cron mode when invoked via the proper Hermes tool binding — but that binding is not available to file-based scripts.

## Verified Alternatives

1. **`execute_code` context**: `from hermes_tools import web_search` works here.
2. **Direct curl**: `subprocess.run(["curl", "-sL", "--compressed", "-A", "Mozilla/5.0", url])` — works for fetching known URLs.
3. **`web_extract` tool**: Returns clean page content for known URLs. Use when you have specific practitioner/business URLs to fetch.

## Session Reference

Aug 31, 2026 cycle: `chicago_search_cycle_20260831.py` attempted import at line 52, failed with `No module named 'hermes_tools'`. Cycle completed without web_search URL discovery; relied on direct curl to known working sources (Wellness.com, Meetup.com).
