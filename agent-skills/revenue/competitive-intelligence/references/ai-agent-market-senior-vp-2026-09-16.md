# AI Agent Market — Senior VP Agent competitive landscape (Sep 16 2026)

Follow-up to `ai-agent-market-senior-vp-2026-09-15.md`. Scanned live via `gh search repos`
(source-first; web_search returned wallpaper results for "background agents").

## The pattern has a name: "background agents" + "agent inbox" + "async tools"
Brian's product thesis — snappy chat + heavy background autonomy + fast return to chat —
is exactly the emerging "background agents" paradigm. Reference impls exist but are all
developer/coding-tool shaped.

## Direct analogs (background agents — async work, return when done)
- Claude Code "background agents" — Anthropic ships natively; canonical reference.
- ColeMurray/background-agents — ★3.2k — OSS reference impl of the pattern.
- kdcokenny/opencode-background-agents — ★389 — async delegation + context persistence.
- ObservedObserver/async-code — ★536 — parallel Claude Code / Codex CLI tasks + UI.
- cyrusagents/cyrus — ★809 — Claude Code background agent for Linear/Slack/GitHub/GitLab.
- cairn-dev/cairn — ★215 — background agent for end-to-end software engineering.
- tensorlakeai/tensorlake — ★998 — serverless runtime for background agentic apps.

## "Snappy return to chat while tools run" (the exact latency ask)
- mikegc-aws/async-agentic-tools — ★41 — "the model keeps talking while tools run in the
  background." Closest match to the snappy-chat requirement.

## Agent inbox / human-in-the-loop UX (background agent pings you)
- cloudflare/agentic-inbox — ★7.7k — self-hosted email + AI agent on Cloudflare Workers.
- langchain-ai/agent-inbox — ★1.1k — inbox UX for human-in-the-loop agents.

## Memory / persistence angle
- letta-ai/letta (f.k.a. MemGPT) — stateful agents with long-term memory that learn.

## Broad autonomous-agent land (context, not direct comps)
- CherryHQ/cherry-studio ★51k, e2b-dev/awesome-ai-agents ★30k, assafelovic/gpt-researcher
  ★29k, Fosowl/agenticSeek ★27k (local Manus), TransformerOptimus/SuperAGI ★17k,
  BlockRunAI/ClawRouter ★6.6k.

## Positioning wedge (the "new idea")
Nobody owns "snappy chat + background autonomy + fast return" as a productized personal
chief-of-staff layer — the pieces exist but are coding-tool shaped. The differentiator:

**Decouple the conversation layer from the execution layer.**
- Altair (Senior VP Agent) = the ONLY thing the user chats with; ships ALL chat /
  connection / gateway / TTS code.
- Lyra (inside SuccessBrian-OS) = headless coordinator agent + a fleet of specialized
  worker processes (16 delegation_worker_types, HWQ gamma worker, systemd operational
  timers). Ships ZERO chat/connection code — because it is never chatted with.

Because Lyra is never chatted with, it stays lean/cheap/swappable; Altair stays the fast
daily partner. Every current agent bundles chat + work in one blob — this splits them.

## Altair ↔ Lyra 24/7 channel (scoped, not total)
Shared context is scoped to: system health, system architecture, system improvement.
Division of labor: Altair = conversational front-end (capture intent, delegate, report).
Lyra = OS operator (runs SBOS, vibe coding, research, MSV scraping, ensures initiatives
actually run and are effective). Tracked in SBOS Goal 1801 + Goal 1808 (Initiative 31).
