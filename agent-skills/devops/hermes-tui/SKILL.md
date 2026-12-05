---
name: hermes-tui
description: Use when working with the Hermes TUI — panes, commands.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Hermes TUI — layout, panes, and background-process visibility

## What the TUI is
- React + Ink (a forked `@hermes/ink` renderer). **TypeScript renders the screen; Python owns sessions, tools, model calls, and command logic.**
- Launch: `hermes --tui` (or `hermes chat --tui`).
- Transport: newline-delimited JSON-RPC over stdio between `ui-tui/src/entry.tsx` (TS) and `tui_gateway/entry.py` (Python, spawned as `python -m tui_gateway.entry`).
- `hermes console` is a separate curated command REPL — NOT the TUI.

## CRITICAL: layout model (correct the common assumption)
The TUI is **SINGLE-COLUMN with overlays — there is NO split-pane / multi-pane layout.**
"Panes" a user refers to are overlays (pickers, prompts, status bar, todo panel), not simultaneous side-by-side views. When asked for a "pane" that stays open showing a live trace, the honest answer is: **not built in** — see the tmux pattern below. Do NOT claim a split-pane feature exists.

## Background work already exists
- `delegate_task` / delegation fan-out runs subagents in the background automatically.
- `/background <prompt>` (aliases `/bg`, `/btw`) spawns a detached prompt via the `prompt.background` RPC; replies `bg <task_id> started`. Completion arrives as the `background.complete` event.

## The live activity trace ALREADY exists (no build needed)
- **Activity lane** — streams `status.update`, `tool.start/progress/complete`, and `subagent.*` events inline as they happen.
- `/agents` (alias `/tasks`) — subagent tree overlay; accepts `pause | resume | unpause | status`.
- `/statusbar` (alias `/sb`) — persistent status bar: `top` / `off` / `bottom`.
- `/details` — toggles `details_mode` (`hidden` / `collapsed` / `expanded`) to reveal tool + subagent detail.
- `/queue` (alias `/q`) — shows/enqueues queued messages.
- Todo panel (`todoPanel.tsx`) and long-running-tool "still working" charms (tools >8s).

## Persistent side pane: tmux is the clean path
No build required. Run the TUI in one tmux pane and a live log tail in the other:
```
tmux new -s hermes
# pane 1: hermes --tui
# pane 2 (Ctrl+b %): hermes logs -f        # follows agent.log: tool calls + subagent spawns
```
`hermes logs [-f] [-n N] [--level LEVEL] [--session ID] [--component NAME] [agent|errors|gateway|gui|desktop|list]`.
Other log names: `errors`, `gateway`, `gui`, `desktop` (Electron boot/backend).

## Useful slash commands (reference)
`/model` `/sessions` (`/switch` `/resume`) `/background` (`/bg` `/btw`) `/skin` `/yolo` `/reasoning` `/fast` `/busy` `/verbose` `/usage` `/stop` `/reload-mcp` `/agents` (`/tasks`) `/replay` `/skills` `/tools` `/billing` `/credits` `/setup` `/logs` `/history` `/save` `/undo` `/retry` `/steer` `/mouse` (`/scroll`) `/indicator` `/compress` `/branch` (`/fork`) `/image` `/personality` `/voice` `/status` `/title` `/density` `/copy` `/paste` `/redraw` `/heapdump` `/mem`.

## Pitfalls
- Do NOT assume the TUI supports multiple simultaneous panes. It does not.
- Don't promise a background trace to a *cron/CLI* session — background fan-out traces (subagent tree, activity lane) only render in the interactive TUI.
- Unrecognized slash commands fall through to the Python gateway (`slash.exec` / `command.dispatch`) — so a missing TUI command may still exist Python-side.

## File map (for inspecting/modifying the TUI)
- `ui-tui/src/app.tsx` — top-level Ink tree
- `ui-tui/src/app/appLayout.tsx` — layout composition
- `ui-tui/src/app/turnStore.ts` — turn state (streaming, tools, reasoning, subagents, todos, activity trail)
- `ui-tui/src/components/appChrome.tsx` — status bar / input row
- `ui-tui/src/components/agentsOverlay.tsx` — subagent delegation overlay
- `ui-tui/src/components/todoPanel.tsx` — todo list
- `ui-tui/src/app/slash/commands/{core,ops,session,billing,credits,setup,debug}.ts` — slash commands
- `tui_gateway/` — Python side (`entry.py`, `server.py` RPC handlers, `slash_worker.py`)

See `references/tui-reference.md` for the full event surface and detailed file map.
