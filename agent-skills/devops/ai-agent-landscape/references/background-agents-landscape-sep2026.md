# Background Agents & Async/Snappy Agent Landscape (Sep 16 2026)

Feeds Goal 1796 (Senior VP Agent — Competitive Landscape Mapping). Scanned via
`gh search repos` (source-first) after web_search returned noise. Star counts are
from the GitHub API at scan time.

## The pattern has a name: "background agents" + "agent inbox" + "async tools"

Brian's product thesis — snappy chat + heavy autonomous background work + fast return
to the chat flow — is a live, named area, not a novelty. The canonical reference is
Anthropic's Claude Code "background agents" (native) and OpenAI's "background agents"
(DevDay Oct 2025) + "agent inbox" concept.

## Direct analogs — background agents (async work, return when done)

| Repo | Stars | What it is |
|------|-------|------------|
| (Claude Code native) | — | Anthropic ships background agents in-product; the reference behavior |
| ColeMurray/background-agents | 3.2k | OSS reimplementation of the background-agents coding system |
| cyrusagents/cyrus | 809 | Claude Code background agent for Linear/Slack/GitHub/GitLab |
| ObservedObserver/async-code | 536 | Run Claude Code/Codex CLI tasks in parallel w/ UI |
| kdcokenny/opencode-background-agents | 389 | Claude Code-style background agents for OpenCode (async + context persistence) |
| cairn-dev/cairn | 215 | Background agent for end-to-end software engineering |
| tensorlakeai/tensorlake | 998 | Serverless runtime for background agentic apps |

## Exact "snappy return to chat while tools run" (the latency ask)

- **mikegc-aws/async-agentic-tools** (★41) — "True async agentic tools: the model keeps
  talking while tools run in the background." Closest match to the snappy-chat requirement.
- wheattoast11/openrouter-deep-research-mcp (★55) — multi-agent async research net.
- tinkerfin-ai/tinkerfin-harness (★15) — async agent runtime w/ AG-UI/SSE streaming.

## Agent inbox / human-in-the-loop UX (background agent pings you)

- cloudflare/agentic-inbox (★7.7k) — self-hosted email + AI agent on Cloudflare Workers.
- langchain-ai/agent-inbox (★1.1k) — inbox UX for human-in-the-loop agents.

## Memory / persistence angle

- letta-ai/letta (f.k.a. MemGPT) — stateful agents with long-term memory that learn.

## Broad autonomous-agent land (context, not direct comps)

CherryHQ/cherry-studio ★51k, e2b-dev/awesome-ai-agents ★30k, assafelovic/gpt-researcher
★29k, Fosowl/agenticSeek ★27k (local Manus), TransformerOptimus/SuperAGI ★17k,
BlockRunAI/ClawRouter ★6.6k.

## Wedge for positioning

All of the above are developer/coding-tool shaped. Nobody owns "snappy chat + heavy
background autonomy + fast return" as a productized personal chief-of-staff layer for
non-developers. That is the Senior VP Agent wedge.
