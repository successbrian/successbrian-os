# OpenClaw monorepo — structure & strip tiers

Sizes (clone working tree, ~828M incl. .git + node_modules; source ≈ 234M):

| dir | size | count | verdict |
|---|---|---|---|
| extensions/ | 123M | 167 | strip ~160, keep ~5 |
| apps/ | 67M | 8 | strip all |
| docs/ | 30M | — | strip |
| packages/ | 11M | 22 | KEEP (core) |
| qa/ | 3.6M | — | strip |
| skills/ | 696K | 52 | strip all |
| crates/ | 652K | 2 | keep node-host/sqlite; strip if possible |
| custodian-skills/ | 40K | — | strip |
| examples/ | 20K | — | strip |
| ui/ | — | web control UI | strip (TUI is core `src/tui/`) |

## KEEP list (derived from live `openclaw.json`, not the tree)
- Core: `packages/*` (22) + `crates/*` + `openclaw.mjs` + `package.json` +
  `pnpm-workspace.yaml` + `config/` + `scripts/`.
- Model providers: `deepseek`, `kilocode`.
- Plugins: `searxng`, `duckduckgo`, `memory-core`.
- Channels: `telegram`, `a2a`, email (`imap`), TUI (core `src/tui/`).

## Strip tiers (from the "lean and mean" pass)
- **Tier 1:** apps/ + all android:*/ios:*/macos:*/windows:*/apple:* build tooling
  (gradle, xcodebuild, xcodegen, fastlane, swift, ktlint); ~160 extensions; 52 skills +
  custodian-skills; docs/ + mint/markdownlint.
- **Tier 2:** ui/ (web control UI + i18n + boot-manifest + playwright); test/ + qa/ (vitest
  + knip + e2e + docker + windows/macos suites — keep one smoke test); deploy/ + Dockerfile
  + docker-compose + fly.toml + render.yaml + appcast.xml; crates/ + node-runtime-*.mjs;
  model-catalog-core → trim to deepseek + kilocode; src/media/ + media-* core packages.
- **Tier 3 (aggressive):** workboard/session-share/team-reports/visitor-access;
  diagnostics-otel + diagnostics-prometheus; i18n (English-only); extensions/lobster +
  icon/appcast assets.

## Progress (2026-09-17)
Fork `successbrian/openclaw` done; shallow clone at `/home/successbrian/repos/openclaw`;
`STRIP-DOWN.md` + `ARCHITECTURE.md` committed on `stripped` branch; pnpm 12.4.0 installed
via corepack; baseline `pnpm install` kicked off. Strip not yet executed.
