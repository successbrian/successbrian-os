# CEO Agent — 3-Agent Architecture (settled Sep 2026)

The stripped OpenClaw runtime for the CEO agent (user-namable; Brian's is **Meghan**,
she/her), plus its deep integration with the two other core agents.

## Topology & pronouns
- **CEO agent (Meghan, she/her)** — OpenClaw, stripped + customized.
- **Sr VP (Altair, he/him)** — forked Hermes agent. **Owns the canonical second brain.**
- **SBOS (Lyra)** — forked Hermes agent.
- ONLY these three get the deep comms channel (better than A2A). All other agents stay
  on the normal A2A hub. (Pronoun correction from Brian: Altair=he, Meghan=she — do not
  say "her own box" for Altair.)

## Deep comms — append-only topic-indexed event log
Not raw chat, not a cache+outbox tangle. ONE append-only log. Envelope:
`id, sender, recipients[], message, sent_at, topics[], status`.
- `topics[]` gives "everything related to {topic}" across the three.
- Postgres-backed, over Tailscale, offline-tolerant (store-and-forward).
- **Extends** existing `intel_buffer` / `knowledge_bridge` (add `topics[]` + `status`),
  don't invent a parallel system.

## Second brain & retention
- **Canonical full log on Altair's box** (portable, travels with him — NOT "eventually
  moves", it STAYS there). Meghan + Lyra read/write directly over Tailscale (~95%+).
- **Default: 14-day rolling cache on the successbrian-os host** (always-on). Keeps
  Meghan/Lyra from being stuck with NO backup server required — the out-of-the-box
  behavior for any user (Brian has no backup server today).
- **Optional: backup server** — full live replica + box-state snapshots, upgrades restore
  from 14 days to full history.
- **Restore** (`restore-<agent>-box`): provision OS + agent runtime, pull config/identity/
  skills, replay log (14 days or full), rejoin Tailscale, health check.
- **No full sync** (Brian pushed back on "sync"): direct remote access + a small offline
  outbox. Deeper history = AnythingLLM + session logs + Postgres (when reachable); web
  search + tools always available.

## Model routing
DeepSeek (`deepseek-reasoner`) primary, KiloCode `:free` fallback (minimax/laguna).
NOT Ollama.

## Drop Redis
`successbrian_outbox` → Telegram collapses to Postgres-native (no `redis-server`, no
`pg-to-redis-outbox-bridge`).

## Migration principle
Run on central Postgres today; migrate to the per-box topology incrementally. Every step
must leave Altair, Lyra, Meghan running — **nothing breaks.**
