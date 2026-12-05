# Infrastructure Topology

Last updated: 2026-06-15

## Owned (always on)

| Machine | Role | Hostname / IP | Specs | Services |
|---------|------|---------------|-------|----------|
| **K11-Alpha** | Primary workhorse | `k11-alpha` (Tailscale: 100.118.53.47) | Ryzen 9 8945HS, 90 GB RAM, 1.8 TB SSD | PostgreSQL (people_unified, llm_trainer), AnythingLLM, 63 Hermes agent profiles, A2A watchdog |
| **Node Zero** | Hostinger VPS | `100.118.196.66` | VPS | A2A Hub (:18087), Redis (:6379), LiteLLM (:4000), Ollama (:11434), n8n (:5678), Nginx (:80) |
| **Foxtrot4** | Scraper + inference node | `foxtrot4` (Tailscale: 100.74.113.109) | Linux, 31 GB RAM, 54 GB SSD | Ollama (gemma4:12b), MSV scraper (4 Playwright workers), platform-scheduler (16 pipeline jobs), tracey batch scripts |
| **New K11** (Jul 2026) | Dedicated inference | TBD | GMKtec K11 (or similar) | Planned: Gemma 4 12B fine-tuned Altair model, ROCm testbed |

## Nice-to-have (unreliable)

| Machine | Role | Notes |
|---------|------|-------|
| **Gamma** | AWS spot instance | ip-172-31-86-20 (Tailscale: 100.118.211.33). Offline 19+ days as of June 2026. Do not build dependencies. |

## Network

- All owned machines connected via Tailscale
- K11-Alpha PostgreSQL listens on Tailscale IP 100.118.53.47:5432 (restarted Jun 15 to pick up listen_addresses change)
- Foxtrot4 authenticates to PostgreSQL as `successbrian` via trust rule for 100.74.113.109/32
- Node Zero runs the A2A hub at 100.118.196.66:18087 (v3.0.0)
- Cross-machine task reports flow: Foxtrot4 → psycopg2 → K11-Alpha PostgreSQL (no psql binary needed on remote)
