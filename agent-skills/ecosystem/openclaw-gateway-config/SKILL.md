---
name: openclaw-gateway-config
description: Use when editing OpenClaw agent model config.
version: 1.0.0
author: altair
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [openclaw, gateway, models, ollama, meghan, lyra, topology]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# OpenClaw Gateway Config

Use when: changing which model an OpenClaw agent runs, diagnosing why a model edit "didn't stick", mapping the local model lanes to ports, or answering "is model X the same as lane Y?".

The gateway (`openclaw-gateway.service`, long-lived node process) runs these agents: `main`, `emailinboxmanager`, `monetizationmgr`, `lyra`, `meghan`.

## Source-of-truth hierarchy (CRITICAL — edit the master, not the mirror)

- **Master config: `/home/successbrian/.openclaw/openclaw.json`.** Defines shared providers under `models` (currently only `sonic` — the 2026-12-04 sweep removed the deepseek/kilo/localqwen/groq providers) and per-agent model refs under `agents.list` (each entry: `id` → `model` string or `{primary, fallbacks}`).
- **Per-agent `/home/successbrian/.openclaw/agents/<id>/agent/models.json` is DERIVED/regenerated** by the running gateway from openclaw.json. A direct edit to it reverts within ~1–2 min (observed: qwen2.5:7b reappeared after a clean patch + verified single-model state). **Edit openclaw.json, then restart the gateway.**
- **Per-agent `provider-config.json`** (e.g. `agents/meghan/provider-config.json`) is a SEPARATE file holding `defaultProvider`/`defaultModel`. Check both `models.json` AND `provider-config.json` before concluding which model an agent actually runs — they can disagree.
- **Cron job model overrides live in SQLite, NOT json.** `state/openclaw.sqlite` → `cron_jobs` table (`payload_model`, `payload_fallbacks_json`, `payload_message`). `cron/jobs.json` no longer exists — only stale `.migrated`/`.bak` snapshots remain. A cron job's own `payload_model` overrides the agent default, so when removing a model, sweep this table too: `sqlite3 state/openclaw.sqlite "SELECT name, payload_model FROM cron_jobs WHERE payload_model LIKE '%<model>%' OR payload_message LIKE '%<model>%'"`. There can be two same-named jobs (one enabled, one disabled) — update the `enabled=1` one.

## Editing checklist

1. `lsattr openclaw.json` first — historically carried `chattr +i`; only `e` is safe to edit. (No immutable flag as of 2026-10.)
2. Edit `/home/successbrian/.openclaw/openclaw.json` — remove/change the model in the shared provider `models` array AND in `agents.list` (they are two places). openclaw.json uses 1-space-per-level indentation; the fuzzy `patch` tool mangles it — after every edit run `python3 -c "import json; json.load(open('openclaw.json'))"` and fix any broken indentation manually.
3. Sweep `state/openclaw.sqlite` `cron_jobs` for the model (`payload_model`, `payload_fallbacks_json`, `payload_message`) and update any override.
4. `sudo -n systemctl restart openclaw-gateway.service` — plain `systemctl` prompts for auth; `sudo -n` is passwordless here.
5. Verify: re-grep the per-agent `models.json`, confirm zero refs in openclaw.json, and check `journalctl -u openclaw-gateway` for the agent's `provider=<...>` line.

## Local model topology (verified Oct 2026)

Source: `/home/successbrian/successbrian-os/tools/model_tiers.py` + `tools/fleet_registry.json` (both "verified 2026-10-04").

| Lane / name | Model | Port | Backend |
|---|---|---|---|
| Sonic | Qwen3.6-35B-A3B Q6_K (workhorse) | :11439 | llama-server |
| Morpheus | 14B (Qwen2.5-14B-Instruct) | :11437 | llama.cpp |
| Penny | MiniCPM/Penny 7B Q6_K | :11438 | llama.cpp |
| (legacy) qwen2.5:7b | Qwen 2.5 7B base | :11434 (base Ollama) | Ollama — usually DOWN |

**qwen2.5:7b is NOT Penny.** Penny = MiniCPM/Penny 7B Q6_K on :11438. `qwen2.5:7b` is the legacy Qwen 2.5 7B model name (the old base-Ollama default). Brian wants it removed; Meghan must never run Ollama.

## Pitfalls

- **Per-agent models.json edits revert** — see hierarchy above.
- **:11434 (base Ollama) is usually DOWN** — empty/no response to `/api/tags`. :11438/:11439 return a 404 JSON `{"error":{"type":"not_found_error",...}}` because they are llama.cpp/llama-server, NOT Ollama — do not mistake that 404 for "down".
- **`FailoverError: Unknown model: kilocode/kilo/auto`** fires in journalctl every ~15s — the kilo provider references a model id the gateway can't resolve. Noise, not a hard blocker, but a sign the kilo provider is misconfigured.
- **agents.list defaults (as of 2026-10-20):** ALL agents → `sonic/qwen-a3b` with NO fallbacks (Brian's Sonic-only sweep, 2026-12-04; the deepseek provider was removed from openclaw.json entirely). qwen2.5:7b is fully removed.
- **`agent_model_catalogs` (SQLite) is a GLOBAL model registry** — lists every known model (claude, gpt, etc.), not per-agent active routing. Seeing a removed model name there is harmless; do not chase it. Active routing lives in openclaw.json `agents.list` + `cron_jobs.payload_model`.

## Meghan rule (Brian-locked)

Meghan reads her inbox and emits a heartbeat — she is NOT a chat agent, and she must NEVER run Ollama. Her default is `sonic/qwen-a3b` (Sonic-only since 2026-12-04); keep it that way.
