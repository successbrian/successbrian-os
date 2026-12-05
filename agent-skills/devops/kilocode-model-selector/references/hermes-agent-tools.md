# Hermes Agent Tools — KiloCode Model Management

## Overview

This session added **Hermes-native tools** (not slash commands) that agents can call programmatically to manage KiloCode gateway models. Distinct from the `/model` CLI command.

## Tool Registration Pattern

Tools are registered in `/home/successbrian/.hermes/hermes-agent/tools/kilocode_model_selector.py` using the `@register_tool` decorator pattern:

```python
from tools.registry import register_tool, Toolset

@register_tool(
    name="kilocode_model_list",
    description="List free/paid text LLMs from KiloCode gateway",
    toolset="kilocode",
    check_fn=lambda: CONFIG_FILE.exists(),
    params_schema={"type": "object", "properties": {"free_only": {"type": "boolean", "default": True}}}
)
def kilocode_model_list(args: dict, ctx: dict) -> dict:
    ...
```

## Toolset Registration

Add toolset to `/home/successbrian/.hermes/hermes-agent/toolsets.py`:

```python
# In _HERMES_CORE_TOOLS list (for all platforms):
"kilocode_model_list", "kilocode_model_current", "kilocode_model_use",
"kilocode_model_status", "kilocode_model_sync",

# New toolset definition:
"kilocode": {
    "description": "KiloCode gateway model management — list/switch/sync free & paid text LLMs",
    "tools": [
        "kilocode_model_list", "kilocode_model_current", "kilocode_model_use",
        "kilocode_model_status", "kilocode_model_sync"
    ],
    "includes": [],
},
```

## Agent Usage

Agents add `"kilocode"` to their `toolsets` array:

```python
# Agent config or task invocation
toolsets: ["kilocode", "terminal", "file", "web"]

# Then call tools:
await call_tool("kilocode_model_list", {"free_only": True})
await call_tool("kilocode_model_use", {"model": "nemotron-ultra-free"})
await call_tool("kilocode_model_status", {})
```

## Critical Bug Fixed: Architecture Filtering

**Problem:** KiloCode API returns `"architecture": null` for most models (not `"MoE"` or `"Dense"` as expected). The original filter `m.get("architecture") == "MoE"` matched **zero** models.

**Fix:** Filter by `model_id` suffix `":free"` and `context_length > 0` instead:

```python
# WRONG - returns empty list
free_models = [m for m in all_models if m.get("architecture") == "MoE"]

# CORRECT - filters by pricing tier
free_models = [m for m in all_models if m.get("model_id", "").endswith(":free") and m.get("context_length", 0) > 0]
```

**Lesson:** Never trust undocumented API fields. Filter by stable identifiers (pricing suffix, context length > 0).

## Tools Summary

| Tool | Purpose | Key Params |
|------|---------|------------|
| `kilocode_model_list` | List models | `{"free_only": true/false}` |
| `kilocode_model_current` | Active model + fallbacks | `{}` |
| `kilocode_model_use` | Switch model | `{"model": "alias-or-full-id"}` |
| `kilocode_model_status` | Full gateway status | `{}` |
| `kilocode_model_sync` | Force fresh sync | `{}` |

## Model Aliases (from config)

```
deepseek-pro           → deepseek/deepseek-v4-pro
nemotron-ultra-free    → nvidia/nemotron-3-ultra-550b-a55b:free
nemotron-super-free    → nvidia/nemotron-3-super-120b-a12b:free
kilo-auto-free         → kilo-auto/free
ling-flash-free        → inclusionai/ling-3.0-flash:free
step-flash-free        → stepfun/step-3.7-flash:free
kat-coder-free         → kwaipilot/kat-coder-pro-v2.5:free
north-mini-code-free   → cohere/north-mini-code:free
laguna-s-free          → poolside/laguna-s-2.1:free
laguna-xs-free         → poolside/laguna-xs-2.1:free
laguna-m-free          → poolside/laguna-m.1:free
current                → model_aliases.current from config
```

## Files Modified This Session

| File | Change |
|------|--------|
| `/home/successbrian/.hermes/hermes-agent/tools/kilocode_model_selector.py` | New tool module (5 tools) |
| `/home/successbrian/.hermes/hermes-agent/toolsets.py` | Added tools to `_HERMES_CORE_TOOLS` + new `"kilocode"` toolset |
| `/home/successbrian/.hermes/profiles/altair/skills/devops/kilocode-model-selector/scripts/kilocode_model_tool.py` | Skill-local script (kept for reference) |