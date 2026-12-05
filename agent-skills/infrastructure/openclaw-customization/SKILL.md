---
name: openclaw-customization
description: Use when forking or stripping OpenClaw into a lean runtime.
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# OpenClaw Customization (fork → strip → lean runtime)

OpenClaw is the MIT-licensed "multi-channel AI gateway" (npm `openclaw`, upstream
`github.com/openclaw/openclaw`, v2026.7.1+). Brian's CEO agent (Meghan) runs on it.
This skill covers forking it and stripping it down to a lean, ecosystem-specific runtime.

## Trigger
"fork OpenClaw" · "strip the CEO agent" · "make OpenClaw lean/mean" · "customize OpenClaw".

## Repo facts (this project)
- Fork: `successbrian/openclaw` (PUBLIC). Local clone: `/home/successbrian/repos/openclaw`.
- `stripped` branch = strip work; `main` tracks upstream for sync.
- Plan docs live IN the repo: `STRIP-DOWN.md` (strip plan), `ARCHITECTURE.md` (3-agent design).
- Build: pnpm 12.4.0 + Node v22.22.3. Install pnpm via
  `corepack enable && corepack prepare pnpm@12.4.0 --activate`. Build = `pnpm build`
  → `scripts/build-all.mts`. It is a big monorepo (~828M, 44k files).

## Workflow
1. **Fork WITHOUT `--clone`** — `gh repo fork openclaw/openclaw --clone` times out on this
   repo. Instead `gh repo fork openclaw/openclaw`, then `git clone --depth 1`.
2. **Map the tree** — `du -sh */` to size the removal surface before cutting.
3. **Derive the KEEP list from the LIVE config, never the tree.** Read `openclaw.json`:
   `plugins.allow` (tools), `models.providers` (providers), each agent's `model` field.
   That tells you the ~5 plugins + ~2 providers + channels actually used; everything else goes.
4. **Strip in batches** — apps/ → skills/ → unused extensions/ → docs/ ui/ test/ deploy/.
   After each batch, update `pnpm-workspace.yaml`, tsconfig paths, and `package.json` scripts,
   then `pnpm build` + boot smoke-test so the gateway stays runnable.
5. Commit each verified batch; keep the fork bootable at every step.

## Pitfalls
- **The gateway REGENERATES agent-level `models.json` on restart.** The authoritative model
  binding is `openclaw.json` → `agents.list[].model` (string, or `{primary, fallbacks}`).
  Writing the agent's own `models.json` gets silently overwritten (verified: writing
  `deepseek` into Meghan's `models.json` came back as `localqwen`+`kilo` after restart).
- **Model routing is Sonic-only — no fallbacks.** (Supersedes the old DeepSeek-primary note; Brian's 2026-12-04 sweep + 2026-12-05 ruling.) Brian:
  "we currently don't use ollama." Existing `localqwen`/`ollama` refs in config are legacy.
- **The `main` agent in `agents.list` IS "Meghan Alpha".** Give it an `agentDir`
  (IDENTITY.md + models.json + memory/) to make it a proper OpenClaw agent with identity.
- OpenClaw bundles its own Node runtime (`node-runtime-*.mjs`, `crates/` Rust node-host) and a
  full web `ui/` (distinct from the core `src/tui/` TUI) — both are strip candidates.
- pnpm is not on PATH by default here; use corepack (above), not `npm i -g`.

## References
- `references/ceo-agent-architecture.md` — settled 3-agent design (deep comms ledger, second
  brain topology, 14-day cache, backup/restore, drop Redis).
- `references/openclaw-strip-map.md` — monorepo structure sizes + keep/strip tiers.
