# Node Topology — Zero vs Alpha

## Critical Distinction

| Node | Host | IP | Role |
|------|------|----|------|
| node-zero | Hostinger VPS | 100.118.196.66 | Infrastructure ONLY: A2A hub (18087), SearXNG (8888), Redis, Deal API (5050), mavity-zero relay. No enrichment workers, no PostgreSQL. |
| node-alpha | K11-Alpha | 100.118.53.47 | Enrichment + DB: all workers (people_enricher, msv_worker, vera_enricher, etc.), PostgreSQL (ecosystem_central, people_unified), monitoring. THIS MACHINE. |

## Key Facts

- **This machine IS node-alpha.** All enrichment writes stay on Alpha.
- **Node-zero provides infrastructure services** (A2A hub, SearXNG, Redis) that Alpha consumes.
- **Enrichment processes do NOT run on node-zero.** They run on Alpha only.
- **Do not confuse the two nodes.** They have different roles, different IPs, and different process sets.

## SSH Access to Node-Zero

- Node-zero is accessible via Tailscale mesh from Alpha.
- `tailscale ssh root@100.118.196.66` fails with host key verification error (key not in Tailscale coordination server).
- Regular `ssh root@100.118.196.66` adds the host key but gets "Permission denied" for both root and successbrian in the current agent session.
- The scripts on Alpha (`zero_monitor.py`, `searxng_hourly_cycle.sh`) CAN SSH in as root successfully. They use a working SSH key that exists on the filesystem but is NOT loaded in the current agent session.
- **When debugging node-zero remotely**: prefer the A2A hub (`http://100.118.196.66:18087/rpc`) over SSH. The hub supports `agents/list` and can relay commands via `mavity-zero`.
- See `references/tailscale-ssh.md` for detailed SSH troubleshooting steps.

## Common Confusion Points

- Node-zero has the A2A hub (port 18087) — it's the "hub" but not the "worker"
- Alpha has PostgreSQL — it's the "database" but not the "hub"
- The hostname `K11-ALPHA` on the Hostinger VPS is misleading — that machine is node-zero, not alpha
- Alpha's Tailscale IP (100.118.53.47) is the real K11-Alpha

## Deal API on Node-Zero

- Deal API on port 5050 returns hardware deals data (craigslist, ebay sources)
- `/api/deals` returns data but often junk (Google Shopping spam, wrong database)
- `/api/v2/listings` is broken (missing `image_url` column)
- Scrapers point to wrong DB (intel_hub_prod vs ecosystem_central)
- Deal scrapers run at 30/5/15 min cycles on node-zero (confirmed by `zero_monitor.py` which SSHes in and runs `pgrep -c -f scraper`)

## Verified: July 29, 2026

During infrastructure triage, Altair investigated whether people enrichment runs on node-zero. Mavity-zero (relay agent on node-zero) had reported "a ton of enriching happening on node zero" before she went down. Investigation confirmed all enrichment is on Alpha. Node-zero runs infrastructure services and deal-scraping only.

- **A2A hub on node-zero**: 9 agents registered, only `mavity-zero` has host=node-zero (role: relay). All other agents are on Alpha.
- **`tailscale ssh` fails** because the host key for `srv1485029.tail957751.ts.net` isn't registered in Tailscale's coordination server. Regular SSH to the IP adds the host key but gets "Permission denied" for auth.
- **`zero_monitor.py`** SSHes into node-zero as root to check scraper process counts (`pgrep -c -f scraper`), confirming scraper processes exist on node-zero.
- **`searxng_hourly_cycle.sh`** SSHes into node-zero as root to manage Docker containers (SearXNG).
- **Working SSH key exists on Alpha's filesystem** but is not loaded in the current agent session. Ask Brian for node-zero SSH credentials.