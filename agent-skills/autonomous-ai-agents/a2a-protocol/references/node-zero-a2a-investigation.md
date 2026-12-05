# Node-Zero A2A Investigation Pattern

## Context
Node-zero (Hostinger VPS, 100.118.196.66) runs an A2A hub at port 18087 that is still operational but has limited RPC support. When investigating remote node infrastructure, use this pattern to determine what's running and where data flows.

## RPC Methods That Work on Node-Zero Hub
- `agents/list` — returns all registered agents with host/role/status
- `agents/status` — requires `agent_id` in params; returns detailed agent info

## RPC Methods That Return -32601 on Node-Zero
- `message/send`, `message/poll`, `message/ack`
- `rpc.discover`, `hub/info`
- `node/list`, `tasks/list`
- `agent/info`, `rpc`

## Alternative Data Sources When A2A RPC Is Limited

### 1. Knowledge Bridge (PostgreSQL)
```sql
SELECT sender, target, subject, left(body, 500) as preview, urgency, created_at
FROM knowledge_bridge
WHERE created_at > NOW() - INTERVAL '7 days'
  AND (body ILIKE '%node-zero%' OR sender = 'mavity-zero')
ORDER BY created_at DESC;
```
The `mavity-zero` agent on node-zero reports cross-agent intelligence via the knowledge bridge. This is the most reliable source for node-zero activity.

### 2. Paste Files
Check `/home/successbrian/.hermes/profiles/altair/pastes/` for historical ecosystem maps and node-zero references.

### 3. Memory Files
Check `/home/successbrian/memory/` for topology maps and infrastructure notes.

## Node-Zero Services (Confirmed Running)
| Service | Port | Status |
|---------|------|--------|
| A2A Hub | 18087 | Operational (limited RPC) |
| SearXNG | 8888 | Up (0 results for test queries) |
| Redis | 6379 | Auth required (password rejected with `mavity-pipeline-2026`) |
| Deal API | 5050 | Operational (returns deals data; `/api/v2/listings` broken) |
| mavity-zero relay | — | Active (role: relay, host: node-zero) |

## Key Finding: Enrichment Runs on Alpha, Not Node-Zero
All people enrichment processes (Vera Enricher, MSV Redis Bridge, People Discovery, Holehe Turbo, PeopleFinders) run on node-alpha (K11-Alpha, 100.118.53.47). Node-zero provides infrastructure services that Alpha consumes but does NOT host enrichment workers.

## SSH Access
SSH to node-zero (100.118.196.66) is denied for both root and successbrian. Use A2A hub + knowledge bridge as alternatives.

## Deal Scrapers on Node-Zero
- Deal scrapers run at 30/5/15 min cycles on node-zero (confirmed by `zero_monitor.py` which SSHes in and runs `pgrep -c -f scraper`)
- `/api/deals` returns junk data (Google Shopping spam, wrong database)
- `/api/v2/listings` is broken (missing `image_url` column)
- Scrapers point to wrong DB (intel_hub_prod vs ecosystem_central)

## Verified: July 29, 2026
During infrastructure triage, Altair investigated whether people enrichment runs on node-zero. Mavity-zero (relay agent on node-zero) had reported "a ton of enriching happening on node zero" before she went down. Investigation confirmed all enrichment is on Alpha. Node-zero runs infrastructure services and deal-scraping only.

- A2A hub on node-zero: 9 agents registered, only `mavity-zero` has host=node-zero (role: relay)
- `tailscale ssh` fails because host key for `srv1485029.tail957751.ts.net` isn't in Tailscale coordination server
- `zero_monitor.py` SSHes into node-zero as root to check scraper process counts
- `searxng_hourly_cycle.sh` SSHes into node-zero as root to manage Docker containers
- Working SSH key exists on Alpha's filesystem but is not loaded in the current agent session