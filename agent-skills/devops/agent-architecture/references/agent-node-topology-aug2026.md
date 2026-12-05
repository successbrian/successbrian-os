# Agent Node Topology — Production Deployment (Aug 25, 2026)

## Final Topology (User-Directed)

| Node | Role | Agents Hosted | Hardware |
|------|------|---------------|----------|
| **DL380 Cluster** | Control Plane + Workers + DB | altair, meghan-alpha, vera, oliabo-edina, gotbackup, trafficstreemz, PostgreSQL, A2A hub | Multi-node, high RAM/storage |
| **Precision 3630** | Gateway: dealsdesk ONLY | dealsdesk (scraping, eBay, Telegram, pricing, alerts) | Dedicated gateway box |
| **K11-Alpha** | Spare / Failover | (empty, hot standby) | 64GB RAM, CPU |
| **F2 (Asus B250M-C)** | Cognitive Inference | qwen2.5:14b, gemma4:12b (meghan, dealsdesk cognitive calls) | CPU inference |
| **Aoostar #1** | Penny Inference | qwen2.5:7b ×2 (workers via A2A) | 24GB LPDDR5X, Radeon 780M |
| **Aoostar #2** | Penny Inference | qwen2.5:7b ×2 (workers via A2A) | 24GB LPDDR5X, Radeon 780M |

## Key Decisions (User Directives)

1. **Aoostars = AI inference ONLY** — No Hermes agents, no gateways, no cron. Pure Ollama API on :11434 via Tailscale mesh.

2. **Precision 3630 = dealsdesk dedicated** — Scraping, eBay APIs, Telegram bot, pricing engine isolated from control plane.

3. **DL380 = Agent Host** — All 7 agents + A2A hub + PostgreSQL primary.

4. **F2 = Cognitive Inference** — Larger models (14B, 12B) for meghan/dealsdesk reasoning calls.

5. **K11-Alpha = Spare** — Hot standby, empty.

## Network Flow

```
dealsdesk (Precision 3630) ──A2A──▶ DL380 (altair/meghan/vera/oliabo/gotbackup/traffic)
       │                              │
       │ Telegram/eBay                │ PostgreSQL
       ▼                              ▼
  External APIs                   DL380 DB
       
F2 (cognitive) ◀──A2A──▶ meghan/dealsdesk (on their nodes)
Aoostars (penny) ◀──A2A──▶ all workers (on DL380)
```

## Inference Routing (A2A → Ollama)

| Agent | Routes To | Model |
|-------|-----------|-------|
| oliabo-edina | Aoostar #1:11434 | qwen2.5:7b (penny) |
| vera | Aoostar #2:11434 | qwen2.5:7b (penny) |
| trafficstreemz | Aoostar #1:11434 | qwen2.5:7b (penny) |
| gotbackup | Aoostar #2:11434 | qwen2.5:7b (penny) |
| meghan-alpha | F2:11434 | qwen2.5:14b, gemma4:12b |
| dealsdesk | F2:11434 | qwen2.5:14b, gemma4:12b |

## Implementation Checklist

### DL380 (Control Plane + Workers)
- [ ] PostgreSQL primary cutover complete
- [ ] A2A hub running on :18087
- [ ] 7 Hermes profiles installed
- [ ] 7 gateway systemd services
- [ ] Tailscale mesh to Precision 3630, F2, Aoostars
- [ ] Cron jobs migrated from K11

### Precision 3630 (dealsdesk Gateway)
- [ ] OS installed
- [ ] Hermes + dealsdesk profile (with Telegram token)
- [ ] Gateway systemd service
- [ ] A2A registration to DL380 hub
- [ ] eBay API keys / scraping dependencies
- [ ] Cron jobs running (listing monitor, pricing, alerts)

### F2 (Cognitive Inference)
- [ ] Ollama running: qwen2.5:14b, gemma4:12b
- [ ] Tailscale mesh to DL380, Precision 3630, Aoostars
- [ ] Exposed on :11434 via Tailscale

### Aoostar #1 (Penny Inference)
- [ ] Ubuntu 24.04 installed
- [ ] BIOS: UMA Frame Buffer = 32GB, TDP = Performance
- [ ] Ollama: qwen2.5:7b (pull ×2 for concurrent)
- [ ] Tailscale mesh
- [ ] Exposed on :11434 via Tailscale

### Aoostar #2 (Penny Inference)
- [ ] Ubuntu 24.04 installed
- [ ] BIOS: UMA Frame Buffer = 32GB, TDP = Performance
- [ ] Ollama: qwen2.5:7b (pull ×2 for concurrent)
- [ ] Tailscale mesh
- [ ] Exposed on :11434 via Tailscale

## Provisioning Commands (Aoostars)

```bash
# On each Aoostar (after Ubuntu install):
# 1. BIOS: UMA Frame Buffer = 32GB, TDP = Performance (65-70W)
# 2. Install Ollama + models
curl -fsSL https://ollama.com/install.sh | sh
ollama pull qwen2.5:7b
ollama pull qwen2.5:7b  # Second pull for concurrent instances

# 3. Tailscale
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up --accept-routes

# 4. Expose Ollama on Tailscale
# Edit /etc/systemd/system/ollama.service.d/override.conf:
# [Service]
# Environment="OLLAMA_HOST=0.0.0.0:11434"
sudo systemctl daemon-reload && sudo systemctl restart ollama

# 5. Verify from DL380:
curl http://aoostar-maco-1.tailnet:11434/api/tags
time curl -X POST http://aoostar-maco-1.tailnet:11434/api/generate \
  -d '{"model":"qwen2.5:7b","prompt":"test","stream":false}'
```

## Agent Hermes Config (Inference Routing)

Each agent's `config.yaml` on DL380/Precision 3630:

```yaml
# oliabo-edina, vera, trafficstreemz, gotbackup
model:
  provider: ollama
  base_url: http://aoostar-maco-1.tailnet:11434  # or #2

# meghan-alpha, dealsdesk
model:
  provider: ollama
  base_url: http://f2-inference.tailnet:11434
```

## Capacity Plan

| Node | Concurrent penny workers | VRAM Used | Notes |
|------|-------------------------|-----------|-------|
| Aoostar #1 | 2 | ~9.4 GB | 16GB VRAM available |
| Aoostar #2 | 2 | ~9.4 GB | 16GB VRAM available |
| **Total** | **4** | — | **4× penny parallel** |

## Migration Order

1. **DL380 ready** — PostgreSQL primary, A2A hub, 7 profiles
2. **Aoostars provisioned** — Ollama + Tailscale verified from DL380
3. **F2 verified** — Cognitive models reachable from DL380
4. **Precision 3630 activated** — dealsdesk gateway + Telegram
5. **Cutover** — Migrate cron jobs, update A2A registrations
6. **K11-Alpha standby** — Verify failover

## Pitfalls

1. **Don't put agents on Aoostars** — User was explicit. Pure inference only.
2. **dealsdesk stays on Precision 3630** — Not DL380, not K11. Dedicated gateway.
3. **A2A hub on DL380** — All agents register there, not K11.
4. **Tailscale mesh required** — All nodes must see each other on tailnet.
5. **Model routing in config.yaml** — Not in code. Agents read base_url from Hermes config.
6. **Concurrent penny** — Pull qwen2.5:7b twice on each Aoostar for 2 parallel workers.