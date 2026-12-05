# LLM Failure Auto-Fixer — Model Section DeepSeek Drift (Sep 9, 2026)

## Problem

`llm_failure_auto_fixer.py`'s `inject_ollama_fallback_all_profiles()` only patches:
- `fallback_providers` array (injects `ollama/qwen2.5:7b` as Priority #1)
- `model` section only if **missing entirely**

It does NOT overwrite existing `model.provider` or `model.default` values. This caused 44 profiles to still have `model.provider=deepseek` / `model.default=deepseek-v4-pro`, triggering verification check (3): "No 'deepseek' in config.yaml: FAIL".

## Root Cause

The auto-fixer's logic:

```python
# OLD - insufficient
if "model" not in config:
    config["model"] = {"provider": "kilocode", "default": "kilo-auto/free"}
elif "provider" not in config["model"]:
    config["model"]["provider"] = "kilocode"
elif "default" not in config["model"]:
    config["model"]["default"] = "kilo-auto/free"
```

This only sets defaults for **missing** keys, not when the keys exist with stale DeepSeek values.

## Fix Applied

Patch to `llm_failure_auto_fixer.py`:

```python
# NEW - handles stale provider/default
model = config.setdefault("model", {})
if model.get("provider") not in (None, "kilocode"):
    model["provider"] = "kilocode"
if model.get("default") not in (None, "kilo-auto/free"):
    model["default"] = "kilo-auto/free"
```

## Verification Results

- 44 profiles cleaned
- All 7 verification checks PASS
- `deepseek_balance_monitor.py` and `verify_deepseek_and_finalize.py` confirm clean state

## Post-Fix Behavior

Running `llm_failure_auto_fixer.py` now reports:
- `Updated: 0, Skipped: 44` (no changes needed if already healthy)
- `RESULT: SUCCESS` (all 7 checks pass)
