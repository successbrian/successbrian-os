# Hardware Node Map — SuccessBrian OS

## Fleet

| Node | CPU | RAM | Role | Tailscale IP | Status |
|------|-----|-----|------|-------------|--------|
| K11-Alpha | Ryzen 9 8945HS, 8c/16t | 96GB DDR5 5600 | Agent hub, PostgreSQL, training | 100.118.53.47 | Online |
| Gamma | AMD Epyc, 64c | ~125GB | Heavy compute, training, enrichment | CHECK | Varies |
| Node Zero | VPS, 4c | 15GB | A2A hub (18087), SearXNG (8888), N8N | 100.118.196.66 | Online |
| Foxtrot4 | VPS | ? | Scrapers | 100.74.113.109 | Online, SSH dead |

## Communication

- **Primary:** A2A Hub on Zero (100.118.196.66:18087) — agent messaging
- **Data:** PostgreSQL on Alpha (100.118.53.47 via Tailscale, /var/run/postgresql locally)
- **Backup:** Vault email (successbrian.vault@gmail.com) — emergency only
- **Search:** SearXNG on Zero (100.118.196.66:8888)

## Databases

- **people_unified** — Alpha, `/var/run/postgresql`, user `successbrian`. 1.77M people.
- **leads_db** — Alpha, 100.118.53.47:5432, user `gamma_fleet`. Pipeline tables.
- **llm_trainer** — Alpha, `/var/run/postgresql`, user `successbrian`. Training data + fleet tables.
- **ecosystem_central** — Alpha, localhost:5432, user `memory_writer`. Legacy, being migrated.

## Fleet Tables (llm_trainer.altair)

- `node_heartbeat` — fleet health (node_name, tailscale_ip, specs, last_heartbeat, status)
- `training_queue` — job routing (model_name, status, priority, claimed_by)
- `gamma_snapshots` — Gamma 15-min state dumps (snapshot_data jsonb)

## Gamma-Specific

- **Environment:** Noisy, 100+ InstantlyClaw clients share the box as user 'node'
- **Data policy:** Process → move to Alpha → purge. Nothing stays.
- **Data movers:** Meghan Assistant 1, Meghan Assistant 2 (DeepSeek API for intelligence)
- **Coordinator:** Meghan-Gamma (knows which agents are ours)
- **Local models:** Ollama (DeepSeek R1 12B, Gemma 4:e4b, Qwen3:8b)
- **No 'mavity' on Gamma. N8N is on Zero, not Gamma. DealDesk moving to Alpha.**
