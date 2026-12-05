# Hermes delegation config — stale provider silently breaks delegate_task

`delegate_task` (sub-agent spawning — the "hand off to background" path) reads its
model from `~/.hermes/profiles/altair/config.yaml` → `delegation:` block
(`delegation.model` + `delegation.provider`).

## Failure signature

```
Cannot resolve delegation provider 'custom:deepseek150b': Unknown provider 'custom:deepseek150b'
```

This means `delegation.provider` points at a `custom:` provider that no longer
exists under `custom_providers`. In Oct 2026 it was `custom:deepseek150b` →
`DeepSeek-V4-Flash-reap-150b` — the Colibri/DeepSeek-150B system removed from
k11-alpha on 2026-10-04 (decision `150b-off-alpha-1004`). Symptom: every
background handoff fails before starting, and Altair chat "feels slow" because
all heavy work gets forced inline instead of delegated.

## Fix

```bash
hermes config set delegation.provider custom:QwenA3B
hermes config set delegation.model qwen-a3b
```

`QwenA3B` (qwen-a3b) is Sonic — Qwen3.6-35B-A3B on `127.0.0.1:11439`. Verify by
re-running a `delegate_task`; it should return `dispatched`, not the provider error.

## Rules

- **config.yaml is agent-protected.** `patch`/`write_file` refuse with
  "Refusing to write to Hermes config file ... use 'hermes config' instead".
  ALWAYS change Hermes config via `hermes config set <key> <value>`, never by
  editing the file directly.
- **`custom:<name>` must exactly match a `custom_providers:` entry `name:`
  (case-sensitive — `QwenA3B`, not `qwena3b`).**
- **`delegation.model` must match the live endpoint's `/v1/models` id**
  (`qwen-a3b`), not a display name.

## Live local endpoints (verified Oct 2026)

| Port | Model id | Lane | Status |
|------|----------|------|--------|
| :11439 | `qwen-a3b` | Sonic (Qwen3.6-35B-A3B) | live — llama-server |
| :11437 | `morpheus` | Morpheus (14B) | live — llama-server |
| :11438 | `penny` | Penny (MiniCPM/Penny 7B) | live — llama-server |
| :11436 | (kilo) | Kilo/laguna | live — llama-server |
| :11434 | — | base Ollama | DOWN (no `/v1/models`) |

Probe: `curl -s http://127.0.0.1:PORT/v1/models | python3 -c "import sys,json; print([m['id'] for m in json.load(sys.stdin)['data']])"`

A 404 JSON body on :11437/:11438/:11439 is normal (llama-server, not Ollama) —
do not mistake it for "down". Only `:11434` (base Ollama) is genuinely down.
