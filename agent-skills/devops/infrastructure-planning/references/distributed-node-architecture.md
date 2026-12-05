# Distributed Node Architecture Pattern

## Context
Capital-constrained home lab with 3+ permanent nodes. DDR3/DDR4/DDR5 mix. Scrapers, inference, training all competing for resources on K11-Alpha (currently overloaded: load avg 55, swap exhausted).

## The KVM Scraper Strategy ($1-3/mo nodes)
**When to use:** Disposable, stateless workloads that need isolation.

### Target Workloads:
- Social media scrapers (Instagram, LinkedIn, etc.) - rate limiting isolation
- SEO tools - 24/7 uptime requirements
- One-off data collection jobs - ephemeral nodes
- Public webhook receivers - static IPs via cheap VPS

### Hosting Options (Priority Order):
1. **Vultr VPC ($1-2/mo)** - Best price/performance, no bandwidth cap
2. **Oracle Always Free ($0)** - 4x KVM instances, good for testing
3. **Hostinger KVM ($5+)** - Avoid unless specific feature needed
4. **Local LXC/Docker** - For trusted, internal workloads

## Node Role Distribution (Current Ecosystem)

### K11-Alpha (Orchestrator Node)
- **Role:** Master brain, coordination, not workhorse
- **Should host:** AnythingLLM, Obsidian, sb-os-api, A2A hub
- **Should NOT host:** Cron jobs, scrapers, training (moved off)

### Node Zero (VPS Relay) 
- **Role:** Scout/relay/storage + A2A hub
- **Current:** Already running SearXNG, Redis, n8n
- **Opportunity:** N8N workflows can bridge Node Zero to K11

### Foxtrot4 (Scraper Node)
- **Role:** Heavy scraping workloads
- **Current:** MSV scraper, platform scheduler

### Proposed Dedicated Nodes:
| Node Type | Budget Target | Role | Primary Service |
|-----------|---------------|------|-----------------|
| R730XD | $400-600 | DB/Server | PostgreSQL, Redis |
| EVO-X2 | $1,499 | Training | Gemma training |
| M6 Ultra | $384 | Inference | Qwen 2.5 72B |
| KVM (x3) | $1-3/mo each | Scrapers | Ephemeral scrapers |

## N8N In-House Integration Pattern
Workflow automation that can run anywhere but benefits from:
- Home-hosted for control (Node Zero or K11-Alpha)
- Public webhook receiver for external triggers
- File-based queue integration with A2A hub

**Architecture:** `N8N → A2A Bridge → Agent Queue → Processing`

## Memory Inflation Hedge (July 2026)
- DDR5 prices: $320-480 for 32GB kit
- No relief until 2028
- Strategy: Buy integrated solutions (EVO-X2 at $1,499 with 128GB) vs separate boards + RAM