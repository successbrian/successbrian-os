# Hermes TUI — event surface + detailed file map

## Event surface (what the TS client handles)
Gateway emits newline-delimited JSON-RPC events to the TUI. Key ones for background/activity tracing:

| Event | Payload |
|-------|---------|
| `status.update` | `{ kind, text }` — activity-lane line |
| `tool.start` | `{ tool_id, name, context?, args_text? }` |
| `tool.progress` | `{ name, preview }` |
| `tool.complete` | `{ tool_id, name, error?, summary?, duration_s?, inline_diff?, todos? }` |
| `subagent.spawn_requested` | `{ subagent_id?, task_index, goal?, depth?, parent_id? }` |
| `subagent.start` | `{ subagent_id?, task_index, goal?, depth?, parent_id? }` |
| `subagent.thinking` / `subagent.tool` / `subagent.progress` | live subagent activity |
| `subagent.complete` | `{ status, summary?, text?, duration_seconds? }` |
| `background.complete` | `{ task_id, text }` — `/background` prompt finished |
| `notification.show` / `notification.clear` | `{ id, key, kind, level, text, ttl_ms? }` |
| `message.start` / `message.delta` / `message.complete` | assistant streaming |
| `thinking.delta` / `reasoning.delta` / `reasoning.available` | reasoning text |
| `clarify.request` / `approval.request` / `sudo.request` / `secret.request` | blocking prompt flows |
| `gateway.ready` / `session.info` / `skin.changed` | session + skin metadata |
| `browser.progress` / `voice.status` / `voice.transcript` | browser + voice |
| `review.summary` / `billing.step_up.verification` | review + billing |
| `error` / `gateway.stderr` / `gateway.protocol_error` / `gateway.start_timeout` | errors |

## Full file map (ui-tui/src)

Top-level:
- `entry.tsx` — TTY gate + render; exits early if stdin is not a TTY
- `app.tsx` — top-level Ink tree
- `gatewayClient.ts` — child process + JSON-RPC bridge to `tui_gateway`
- `gatewayTypes.ts` — gateway event / RPC types
- `theme.ts` / `banner.ts` / `types.ts`

`app/` (state + composition):
- `appLayout.tsx` — top-level layout
- `turnStore.ts` — turn state (streaming, tools, reasoning, subagents, todos, activity trail)
- `turnController.ts` — turn lifecycle driver (streams, tools, reasoning, interrupt)
- `delegationStore.ts` — subagent spawn caps + overlay accordion
- `spawnHistoryStore.ts` — ring (last 10) finished subagent fan-out snapshots (for `/replay`)
- `useLongRunToolCharms.ts` — ambient "still working" messages for tools >8s
- `useConfigSync.ts` — polls config mtime every 5s, applies display settings
- `useSubmission.ts` / `useComposerState.ts` / `useInputHandlers.ts` / `useSessionLifecycle.ts` / `useMainApp.ts`
- `createGatewayEventHandler.ts` / `createSlashHandler.ts`
- `overlayStore.ts` / `uiStore.ts` / `inputSelectionStore.ts` / `gatewayContext.tsx` / `gatewayRecovery.ts` / `scroll.ts` / `setupHandoff.ts`

`slash/` — registry + `commands/{core,ops,session,billing,credits,setup,debug}.ts`

`components/`:
- `appChrome.tsx` — status bar, input row, completions
- `agentsOverlay.tsx` — subagent delegation overlay
- `todoPanel.tsx` — todo list panel
- `appLayout.tsx` / `appOverlays.tsx` — layout + overlay routing
- `branding.tsx`, `markdown.tsx`, `streamingAssistant.tsx`, `streamingMarkdown.tsx`, `textInput.tsx`, `thinking.tsx`, `messageLine.tsx`, `queuedMessages.tsx`, `modelPicker.tsx`, `skillsHub.tsx`, `pluginsHub.tsx`, `prompts.tsx`, `maskedPrompt.tsx`, `billingOverlay.tsx`, `fpsOverlay.tsx`, `helpHint.tsx`, `overlayControls.tsx`, `activeSessionSwitcher.tsx`, `themed.tsx`

`lib/` — `liveProgress.ts` (todo helpers + tool-shelf message assembly), `subagentTree.ts` (subagent tree flattening), `perfPane.tsx` (FPS/render perf overlay), `text.ts` (tool trail builders), plus clipboard/editor/history/terminal/platform utilities.

`sdk/` — experimental widget SDK (`userWidgets.ts`, `apps/{gridTest,dialogTest,ticker}.tsx`, `widgetGrid.ts`) — not wired into the main app layout.

## Python side (tui_gateway/)
- `entry.py` — stdio entrypoint
- `server.py` — RPC handlers + session logic
- `render.py` — optional rich/ANSI bridge
- `slash_worker.py` — persistent HermesCLI subprocess for slash commands

## Config knobs relevant to the TUI
- `statusbar` — status bar mode (`top` / `off` / `bottom`), toggled by `/statusbar`
- `details_mode` — detail visibility (`hidden` / `collapsed` / `expanded`), toggled by `/details`
- `skin` — theme/branding overrides via `/skin`
