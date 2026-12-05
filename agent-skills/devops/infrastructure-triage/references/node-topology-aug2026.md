# Two-Node Topology & Service Distribution — Aug 2026

## Node Overview

| Node | Hostname | Tailscale IP | Role |
|------|----------|--------------|------|
| **K11-Alpha** (THIS MACHINE) | `k11-alpha` | 100.118.53.47 | **Enrichment + DB + Pipeline + Cron** |
| **Node-Zero** (Hostinger VPS) | `node-zero` | 100.118.196.66 | **Infrastructure Only** (A2A Hub, SearXNG, Redis, Deal API) |

## Service Distribution (Confirmed Aug 22, 2026)

### K11-Alpha (Alpha) — Runs HERE
- **All enrichment workers**: `people_enricher.py`, `msv_worker.py`, `people_discovery_swarm.py`, `vera_enricher.py`, `holehe_turbo.py`
- **PostgreSQL**: `ecosystem_central`, `people_unified` (local Unix socket)
- **Hermes gateways**: altair, oliabo-*, dealsdesk, lyra, meghan-alpha, trafficstreemz, vera, enrichment-specialist, blog-specialist, muncheye, real-estate-lead, ai-scout, etc.
- **Cron scheduler**: 385+ jobs across profiles
- **Ollama**: Local models (CPU-only, slow)
- **Mavity**: Watchdog (systemd timer, every 3 min)

### Node-Zero (Zero) — Runs THERE
- **A2A Hub**: `http://100.118.196.66:18087` (port 18087)
- **SearXNG**: `http://100.118.196.66:8888` (port 8888)
- **Redis**: Separate auth (`mavity-pipeline-2026` — different from Alpha)
- **Deal API**: `http://100.118.196.66:5050` (port 5050) — deal scrapers
- **mavity-zero**: Relay agent (A2A registered)
- **SSH access**: `ssh root@100.118.196.66` (working key on filesystem, not loaded in agent session)

## Critical Data Flow Rules

1. **Enrichment writes to Alpha ONLY** — Enrichment processes on Alpha connect to LOCAL databases (127.0.0.1 or Unix socket). They write to Alpha, NOT to Node-Zero.

2. **Alpha CONSUMES Zero's infrastructure** — Alpha's workers use A2A hub, SearXNG, Redis, Deal API from Node-Zero.

3. **People discovery is LOCAL ONLY** — `people_discovery_swarm.py` uses empty `host` strings (local Unix socket only). It CANNOT work remotely.

4. **Deal API issues on Zero**:
   - `/api/deals` returns data but often junk (Google Shopping spam)
   - `/api/v2/listings` broken (missing `image_url` column)
   - Scrapers point to wrong DB (`intel_hub_prod` vs `ecosystem_central`)

## Debugging Principles

### When debugging data flow:
- Check where each process connects via `ps aux | grep <process>` and look at connection strings in source code
- **Pitfall**: Assuming enrichment writes go to Node-Zero because that's where the A2A hub is — they don't

### When checking machine status:
- Run `hostname` FIRST. If K11 were truly down, you wouldn't be running.
- **Pitfall**: Don't report a machine as "down" without checking if you're ON it. DNS resolution failure, wrong IP, and "no route to host" are connectivity issues, not proof the machine is dead.

### Database connections:
- **Alpha (local)**: `psql -h localhost -U successbrian -d people_unified` (Unix socket/peer auth)
- **Zero (remote)**: Only A2A hub, SearXNG, Redis, Deal API — NO PostgreSQL

## SSH Access to Node-Zero

```bash
# Regular SSH works (key exists on filesystem)
ssh root@100.118.196.66 'hostname'

# tailscale ssh FAILS: "No ED25519 host key is known"
# Host key not registered in Tailscale coordination server

# Workaround for agent sessions without loaded key:
ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null root@100.118.196.66
```

**Pitfall**: `tailscale ssh` uses MagicDNS resolution and checks host keys against Tailscale coordination server. Regular SSH to IP works but may get "Permission denied" if session's SSH key isn't authorized.

## Scripts That Work on Zero (Not Loaded in Agent Session)

- `/home/successbrian/.hermes/scripts/zero_monitor.py` — SSHes to Zero, runs `pgrep -c -f scraper`
- `/home/successbrian/.hermes/scripts/searxng_hourly_cycle.sh` — SSHes to Zero as root, manages Docker containers

These scripts use a working SSH key on the filesystem that is NOT loaded in the current agent session.

## A2A Hub on Node-Zero

```bash
# List agents
curl -s -X POST "http://100.118.196.66:18087/" \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","id":1}'

# Check specific agent messages
curl -s "http://100.118.196.66:18087/agent/altair/messages?status=pending"

# RPC limitations: Only agents/list and agents/status work. Most A2A methods return -32601.
# Fallback: Use PostgreSQL knowledge_bridge table for cross-agent intelligence.
```

## When to Use Which Node

| Task | Use Node |
|------|----------|
| Run enrichment worker | Alpha (local DB) |
| Query people_unified | Alpha (local Unix socket) |
| Search web via SearXNG | Zero (http://100.118.196.66:8888) |
| Send A2A message | Zero (hub at 18087) |
| Check Redis | Zero (different auth!) |
| Run cron job | Alpha (local gateway) |
| Deal scraper API | Zero (port 5050) |
| SSH to manage services | Zero (ssh root@100.118.196.66) |

## Redis Auth — Per Node

| Node | Password |
|------|----------|
| Alpha | `RedisA2A2026SecurePass` (from redis-a2a-integration skill) |
| Zero | Different — check Node-Zero's env files |

**Pitfall**: Using Alpha's Redis password on Node-Zero (or vice versa) fails with NOAUTH. Each node has its own Redis auth.

```bash
# Test
redis-cli -a <password> ping
# NOAUTH = wrong password for that node
```

## Summary

**Alpha = Enrichment Engine** — all the heavy lifting, DB writes, cron jobs, gateways
**Zero = Infrastructure Backbone** — A2A hub, search, Redis, deal API, relay

Don't mix them up. When something's broken, ask: "Which node does this run on?" before debugging.