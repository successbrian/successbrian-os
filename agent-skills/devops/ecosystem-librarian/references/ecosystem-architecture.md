# Ecosystem Architecture

See `/home/successbrian/ECOSYSTEM_ARCHITECTURE.md` for the full canonical document.

Key points:
- **K11-Alpha** (100.118.53.47) — Primary workhorse, PostgreSQL, AnythingLLM, Hermes agents
- **Node Zero** (100.118.196.66) — Hostinger VPS, A2A hub, Redis, LiteLLM, Ollama, n8n
- **Foxtrot4** (100.74.113.109) — Scraper node, MSV scrapers, Oliabo intelligence, Gemma 4
- **Gamma** (AWS spot) — Unreliable, nice to have
- **New K11** (July 2026) — Dedicated inference/training
- **A2A Hub** at Node Zero, port 18087, JSON-RPC 2.0
- **55 registered agents** across all nodes
- **Agent hierarchy:** Brian → Meghan (CEO) → Altair (librarian/infra) → Vera, Lyra, scouts
