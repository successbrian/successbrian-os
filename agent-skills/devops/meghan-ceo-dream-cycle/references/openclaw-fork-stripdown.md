# OpenClaw fork + strip-down (Sep 17 2026)

Brian: "fork Meghan's OpenClaw code and start a public github if there isn't one
already, then start stripping down the code to just what our altair /
lyra-successbrian-os / ceo agent model needs."

## Upstream

- Repo: `github.com/openclaw/openclaw` (org `openclaw`). MIT license. v2026.7.1-2.
- Description: "Multi-channel AI gateway with extensible messaging integrations."
- npm package `openclaw@2026.7.1-2` (entry `openclaw.mjs`); installed binary at
  `~/.local/share/fnm/node-versions/v22.22.3/installation/bin/openclaw`.

## Fork

- Forked → `successbrian/openclaw` (PUBLIC). Clone: `/home/successbrian/repos/openclaw`.
- Monorepo scale: 828M, ~44,000 files. `pnpm` workspace (`packages/*`, `extensions/*`,
  `examples/*`, `ui`, `.`).
- Branch: `stripped` (holds `STRIP-DOWN.md`); `main` tracks upstream for sync.

## Structure

| Dir | What | Strip? |
|-----|------|--------|
| `packages/` (22) | core: agent-core, llm-core, model-catalog-core, plugin-sdk, plugin-package-contract, sdk, gateway-client/protocol, ai, retry, terminal-core, tool-call-repair, markdown-core, normalization-core, memory-host-sdk, net-policy, workboard-contract, acp-core, session-url-contract, mermaid-renderer, media-* | KEEP all |
| `crates/` | Rust native: openclaw-gateway-client, openclaw-node-host (node-sqlite) | KEEP |
| `extensions/` (~150) | model providers + channels + tools | KEEP ~6, strip rest |
| `skills/` (52) | consumer skills (1password, notion, obsidian, spotify, himalaya, …) | STRIP all |
| `apps/` | android, ios, macos, linux, mobile, swabble, shared | STRIP all |
| `custodian-skills/` | add-model-provider, configure-channel, diagnose-gateway, cloud-image-bake | TBD |

## Keep list (derived from the live `~/.openclaw/openclaw.json`)

The 3 agents reference exactly this surface:
- **Model providers** (`extensions/`): `deepseek` (deepseek-reasoner primary),
  `kilocode` (free-model gateway fallback). **NOT `ollama`** — "we don't use
  ollama" (the `localqwen` provider + `ollama` plugin in `openclaw.json` are
  stale; lyra's `model: "localqwen/qwen2.5:7b"` still points at Ollama).
- **Plugins** (`plugins.allow`): `searxng`, `duckduckgo`, `deepseek`,
  `memory-core`.
- **Channels** (Brian, Sep 17): `telegram`, `tui` (core CLI, not an extension), email (`imap`), `a2a`.
- **Drop Redis** (separate ecosystem refactor, not OpenClaw code): collapse `successbrian_outbox → pg-to-redis-outbox-bridge → redis → successbrian-svc → Telegram` into Postgres-outbox → Telegram direct; remove `redis-server`.
- Deep comms + second-brain architecture (Altair's box canonical, Tailscale, 14-day cache, no full sync) is in SKILL.md §"Deep 3-Agent Comms + Second Brain Architecture".
- Everything else in `extensions/` (~145) is strippable: every other provider
  (anthropic/openai/mistral/groq/xai/gemini/vertex/litellm/vllm/lmstudio/…),
  every other channel (discord/slack/whatsapp/signal/imessage/matrix/msteams/
  sms/irc/…), and all media/voice/tts/music/3d/document/coding integrations.

## Execution order

1. Boot-smoke-test the full fork to establish a working baseline first.
2. Remove `apps/`, `skills/`, unused `extensions/` in batches — updating
   `pnpm-workspace.yaml` + `tsconfig` paths + `package.json` each batch.
3. `pnpm build` + boot check after EVERY batch (keep the gateway runnable).
4. Push on `stripped`; keep `main` tracking upstream.

## OpenClaw agent anatomy (how to make an agent a real OpenClaw agent)

A "real" OpenClaw agent lives in the gateway config + an agent dir, NOT a bare
systemd Python script:

- `~/.openclaw/openclaw.json` → `agents.list[]` entry: `id`, `name`,
  `identity.name`, `agentDir` (path to `.../agent/`), `model` (string OR object
  `{"primary": "deepseek/deepseek-reasoner", "fallbacks": ["kilocode/minimax/minimax-m3:free", ...]}`), `workspace`.
- Agent dir (`agentDir/`): `IDENTITY.md` (the agent's SOUL), `models.json`,
  `memory/`, `sessions/`, `openclaw-agent.sqlite`.
- Event-driven wake = `hooks.mappings[]` with `"action": "wake"`, `"agentId"`,
  `"wakeMode": "now"`, `"textTemplate": "{{.message}}"` — a webhook POST to
  `http://<gateway>:18789/hooks/<path>` wakes the agent's session.
- Periodic review = `agents.defaults.heartbeat.every` (default `"30m"`).

**GOTCHA (verified):** the gateway **regenerates the agent-level `models.json`
on restart** — it dropped a hand-written `deepseek` entry and rewrote
`localqwen`+`kilo`. The authoritative model binding is the `openclaw.json`
`agents.list[*].model` string, NOT the agent's `models.json`. Validate
`openclaw.json` with `python3 -c "import json;json.load(open(...))"` after edits.

## Reusable lessons from this session

1. **Fix the SOURCE, not the pipe.** Brian: "bridge? i want a real actual fix,
   not just a patch." When an agent is producing garbage (refusal loop + idle
   spam + blind inputs), a downstream router that re-homes the garbage into a
   cleaner destination is a patch — the fix is at the source (remove the poison
   prompt, add idle-skip, feed it real inputs).
2. **Decision agents are EVENT-DRIVEN, not timer loops.** "she shouldn't run
   every 60 seconds; is she seriously making decisions that often?" A CEO makes
   decisions when intel arrives (LISTEN/NOTIFY or hook wake), not on a 60s poll
   that finds nothing 1,440×/day.
3. **Agents live in their proper home.** "she should be an OpenClaw agent."
   Persistent-identity agents belong in OpenClaw (agentDir + IDENTITY.md +
   memory + sessions); Hermes schedules/orchestrates them. Don't wrap an agent
   in a stateless standalone script + systemd when the ecosystem convention is
   an agent home.
