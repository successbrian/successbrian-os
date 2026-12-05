# AI Agent Market — "Senior VP Agent" Competitive Map (2026-09-15)

Market landscape research to validate Brian's "Senior VP Agent" product idea (a daily strategic
right-hand / chief-of-staff agent: thinks WITH you, takes notes, delegates, researches, manages ops —
NOT a CEO replacement, NOT a narrow task assistant). Brian's own deployment: "Altair" (senior VP agent)
under "Meghan" (CEO agent), self-hosted on ~$1,600 owned hardware.

## Verified players by category

| Category | Players found | Position | Pricing model | Self vs SaaS |
|---|---|---|---|---|
| AI chief of staff | **Xembly** | WAS the flagship; now **defunct** (domain → gambling spam) | was per-seat SaaS | SaaS |
| AI exec assistant (narrow) | Motion, Reclaim.ai, Clockwise, Fyxer, Lindy, Harvey, Artisan "Ava", 11x "Alice", Sierra, Amelia | one task domain each (calendar/email/meetings/SDR/legal/support) | SaaS sub / per-seat; Fyxer ~$22.50/mo | SaaS |
| AI CEO / autonomous | ChatDev, MetaGPT, AutoGPT, CrewAI, Devin (Cognition), Truth Terminal, ai16z→ElizaOS | experiments/frameworks, not sold daily products | open-source free; Devin ~$500/mo | mostly self-hosted |
| General copilots | ChatGPT, Claude, Gemini, Microsoft Copilot, Perplexity, Grok | universal assistant, no role identity | free + ~$20/mo (Pro $200) | SaaS, metered |
| Self-hosted agent infra | n8n, OpenHands, Dify, Flowise, LangGraph, AutoGen, BabyAGI, Ollama/llama.cpp/vLLM/OpenWebUI | DIY builders + local serving (Brian's layer) | open-source | self-hosted |

## Synthesis (the conclusion to reuse)

- **(A) "Senior VP" is EMPTY as a named position.** Chief-of-staff was claimed by Xembly (now dead);
  exec assistants are crowded but narrow; "AI CEO" is experiments-only and a bad psychological frame;
  general copilots are universal but role-less and metered.
- **(B) It's the trusted-operator layer**: above narrow task assistants, below the CEO-replacement
  fantasy — a daily partner with durable memory, real-time co-thinking, and a delegation layer that
  manages OTHER agents (Altair→workers architecture).
- **(C) Three lead angles:**
  1. Own the naming — "your daily Senior VP / right-hand; not CEO, not assistant" (white space Xembly abandoned).
  2. "Infrastructure Plumber" — self-hosted on owned hardware, ~$0 marginal cost, data never leaves the box (anti-SaaS/anti-metering, incumbents can't copy).
  3. Agent-of-agents — a VP who runs a team of narrow agents, not one more single-purpose bot.

## Method note (spam-polluted search backend)
SearXNG returned gambling/casino/dictionary/religious noise on clean queries this session. Cross-verified
via direct domain checks (curl product homepage) and the Wikipedia API. The strongest single signal:
xembly.com now serves a "Mahadev Book" betting site → company defunct.
