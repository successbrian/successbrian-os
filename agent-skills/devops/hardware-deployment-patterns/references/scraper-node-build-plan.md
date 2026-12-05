# Dedicated Scraper Node Build Plan

**When:** Deploying a low-power mini PC as an isolated Waydroid + Playwright scraper node.

## Real Build: Lenovo M700 Tiny (Aug 2026)

| Component | Actual Spec |
|-----------|-------------|
| Machine | Lenovo ThinkCentre M700 Tiny |
| CPU | i3-6100T (2C/4T, 3.2 GHz, 35W TDP, Skylake) |
| RAM | 12 GB DDR4 |
| Disk | 256 GB Patriot SSD |
| OS | Ubuntu 26.04 LTS |
| Network | WiFi (included) + optional wired |
| GPU | Intel HD 530 (integrated) — enough for Waydroid rendering |
| Role | Dedicated scraper — Waydroid + Playwright |
| Tailscale name | TBD (foxtrot6 or similar convention) |

Full build plan at: `/home/successbrian/.hermes/profiles/altair/builds/m700-scraper-node.md`

## Hardware Sweet Spot (General)

| Component | Minimum | Sweet Spot |
|-----------|---------|------------|
| CPU | 2C/4T | i3-6100T (3.2 GHz, 35W) |
| RAM | 12 GB | 16 GB |
| Disk | 256 GB SSD | 512 GB NVMe |
| OS | Ubuntu 26.04 LTS | Ubuntu 26.04 LTS |
| Network | WiFi (placement freedom) | Wired (24/7 reliability) |

## RAM Budget (12 GB baseline — M700 Tiny, real)

| Component | RAM |
|-----------|-----|
| Ubuntu + Tailscale | 1.3 GB |
| Playwright + 2 Chromium contexts | 3.0 GB |
| Waydroid + 1 app | 5.0 GB |
| Scraper API server (Node.js) | 0.3 GB |
| **Total** | **9.6 GB** |
| **Free** | **2.4 GB** |

Stagger Playwright and Waydroid if running simultaneously. Cgroup MemoryMax caps recommended.

## Architecture Decision

**Lightweight API server (Express on :3100) > Full Hermes gateway** — saves 1-2 GB RAM. Endpoints:
- `POST /scrape/playwright` — {url, waitFor, actions[], extract}
- `POST /scrape/waydroid` — {app, actions[], screenshot}
- `GET /health`

Data ships directly to K11's PostgreSQL via Tailscale IP.

## How It Fits the Fleet

| Machine | Role |
|---------|------|
| K11-Alpha | Ollama + AnythingLLM + agents |
| DL380 #1 | Postgres primary |
| DL380 #2 | Postgres replica / Proxmox overflow |
| Precision 3620 | DealsDesk (DB + API + agent + scrapers) |
| M700 Tiny | Dedicated scraper (Playwright + Waydroid) |

Specialized ecommerce scrapers (Amazon, Walmart, Wix, wholesale sites) move from Node-Zero to Precision 3620. Node-Zero retains A2A hub + SearXNG.

## Key Principle

Isolation. Scraper gets IP-banned = K11 doesn't care. Blast radius contained. This is the scraper node's superpower.
