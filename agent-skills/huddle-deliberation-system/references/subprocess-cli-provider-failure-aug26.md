# Subprocess CLI Provider Failure — Aug 26 2026 Diagnosis

## Problem
When invoking Hermes agents via `subprocess.run(['hermes', '--profile', profile, ...])` — as `run_all_deliberation.py` and `run_huddle.py` do — an exhausted or misconfigured LLM provider causes **total failure with no fallback**, and even switching providers in subprocess context produces a different failure. This is the same pitfall documented in the Saturday deliberation skill, but confirmed with concrete repro here.

## Verified symptoms (Aug 26 2026)

### Symptom 1 — DeepSeek 402 → subprocess hangs
```
hermes --profile altair --provider deepseek -m deepseek-chat -z "hello"
```
- `hermes auth list --profile altair` shows: `deepseek DEEPSEEK_API_KEY exhausted invalid_request_error (402)`
- The CLI hangs in a retry loop — subprocess.TimeoutExpired after 30–45s with **no output, no clean error**
- The DeepSeek key belongs to InstantlyClaw.com (not Brian) — per standing order, do NOT attempt to refill

### Symptom 2 — Any other provider in subprocess → 'No LLM provider configured'
```
hermes --profile altair --provider openrouter -m google/gemini-2.5-flash -z "hello"
```
- Output: `hermes -z: agent failed: No LLM provider configured. Run 'hermes model' to select a provider, or run 'hermes setup' for first-time configuration.`
- The `hermes` CLI invoked as a subprocess **cannot load provider config or hermes_tools**
- Same for `gemini`, `kilocode` (rate-limited 429), `openrouter` (available in-process only)

### Why delegate_task works but subprocess CLI doesn't
- `delegate_task` runs **in-process** within the main Hermes session — it has full access to `hermes_tools`, provider credentials, skills, DB connections, and the fallback chain
- `subprocess.run(['hermes', ...])` spawns an **isolated CLI process** that:
  - Cannot access `hermes_tools` (the Python module that enables programmatic agent interaction)
  - Cannot resolve provider config from the profile's credential store
  - Has no fallback chain — if the hardcoded provider fails, the call dies

## Scope
This affects ANY script that shells out to `hermes` CLI for agent invocation:
- `/home/agents/workspace/scripts/run_all_deliberation.py` (hardcodes `--provider deepseek`)
- `/home/successbrian/scripts/run_huddle.py` (subprocess CLI for programmatic huddles)
- Any future script using `subprocess` to invoke `hermes chat -q`

## Resolution
**Use `delegate_task` in the main Hermes session** for any multi-agent deliberation that needs all agent perspectives. This is the only path that works when providers are exhausted — `delegate_task` uses the full in-process provider fallback chain (DeepSeek → KiloCode free → Nemotron → Gemini/OpenRouter) and has access to all skills, DBs, and hardware state.

If you must use the subprocess CLI path, first verify the target provider is funded via `hermes auth list --profile <profile>` and select a model with `hermes model`. But be aware: there is **no automatic fallback** in subprocess context — one exhausted provider kills the whole batch.