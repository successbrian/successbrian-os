---
name: hermes-reasoning-config
description: "Use when tuning Hermes reasoning effort (speed vs accuracy)."
version: 1.0.0
tags: [hermes, config, reasoning-effort, snappy, fork, altair, accuracy]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hermes Reasoning Config (speed vs accuracy split)

Brian's standing order: COMMS snappy, THINKING accurate — never "think faster", think RIGHT,
and do it in the background. The actual code lever is Hermes' `reasoning_effort` knob.

## The config levers

- `agent.reasoning_effort` — FRONT-END thinking level. `minimal` = snappy; `low` = a bit more
  comprehension; `medium` = default; `high`/`xhigh`/`max`/`ultra` = deep. Valid values:
  none | minimal | low | medium | high | xhigh | max | ultra.
  `hermes config set agent.reasoning_effort minimal`
- `delegation.reasoning_effort` — BACKGROUND/subagent thinking. Set `high` so delegated work
  stays accurate while the front-end stays fast.
  `hermes config set delegation.reasoning_effort high`
- `agent.reasoning_overrides` — per-model overrides; takes precedence over `agent.reasoning_effort`.
- `agent.snappy_ack` — fork feature (config flag + runtime hook in run_agent.py): persist the user
  prompt, ack "Ready." immediately, run the full disassembly/planning in the BACKGROUND, then
  inject questions one at a time. (Flag added; hook implementation is a separate task.)

- `display.show_reasoning` — controls whether the model's reasoning/thinking STREAM is
  painted in the TUI before each reply. `false` hides it (Brian's standing order: "i do not
  need to see your ongoing 'thinking'"). The deep thinking still happens; it just stays off
  screen. `hermes config set display.show_reasoning false`
- `display.show_cost` — status-bar $ ticker. `false` mutes it.
- `display.show_commentary` — Codex Responses commentary channel (mid-turn narration); only
  visible when `show_reasoning` is on. `interim_assistant_messages` — natural mid-turn status
  messages. Both default `true`; relevant only if a platform's noise needs further trimming.

Config lives at `~/.hermes/profiles/<name>/config.yaml`. NEVER hand-edit — use
`hermes config set KEY VAL` (a stray indent corrupts the file and breaks the live gateway).
`display.*` changes take effect live (next turn); `agent.*`/`delegation.*` apply on the next
turn/restart (prompt-caching invariant).

## How to discover these knobs

The bundled `hermes-agent` skill's `references/configuration.md` under-documents reasoning_effort.
To find the truth, grep the fork source (`~/.hermes/hermes-agent/`) for `reasoning_effort` —
it surfaces in `hermes_cli/config_defaults.py` (agent section), `hermes_cli/main.py`
(`_current_reasoning_effort` reads `agent_cfg.get("reasoning_effort")`), and
`tools/delegate_tool.py` (`delegation_cfg.get("reasoning_effort")`).
Fork: origin = `successbrian/altair-senior-vp-agent`, upstream = `NousResearch/hermes-agent`.

## Pitfalls

- `hermes config set agent.reasoning_effort ...` may warn "not a recognized config key" and suggest
  `agent.reasoning_overrides` — that is a false alarm from the CLI's known-keys list; the runtime
  reads `agent.reasoning_effort` correctly.
- "minimal" = snappy but shallow; if quick reads start missing nuance, bump to `low`. If still not
  snappy enough, drop to `none`.
- Snappy comms is NOT "think faster" — it is "keep the channel clear while the accurate thinking
  runs in the background (delegate_task / terminal background)."
- Don't confuse this with the BEHAVIORAL loop (see `snappy-intake` skill): config sets the model's
  reasoning budget; the loop pattern (ingest → short reply → background) is the other half.
