# Session Reference — 2026-07-29 Infrastructure Triage

## Session Summary

Investigated whether people enrichment processes are running on node-zero (100.118.196.66). Mavity-zero (a relay agent on node-zero) had reported "a ton of enriching happening on node zero" before she went down.

## Findings

1. **No people enrichment on node-zero.** All enrichment workers (Vera Enricher, MSV Redis Bridge, People Discovery, Holehe, PeopleFinders) run on Alpha (100.118.53.47).

2. **Node-zero runs infrastructure services only:** A2A hub (port 18087), SearXNG (port 8888), Redis, Deal API (port 5050), mavity-zero relay agent.

3. **Deal scrapers on node-zero** run at 30/5/15 min cycles — these are deal scrapers (hardware deals from craigslist/ebay), not people enrichment scrapers.

4. **mavity-zero is a relay agent** on node-zero that monitors Alpha's enrichment processes and reports back via the knowledge bridge. The "ton of enriching" she referred to was the enrichment backlog on Alpha (1.2M+ pending tasks).

## SSH Access Issues

- `tailscale ssh root@100.118.196.66` fails: "No ED25519 host key is known for srv1485029.tail957751.ts.net"
- Regular SSH gets "Permission denied" for both root and successbrian
- Scripts on Alpha (`zero_monitor.py`, `searxng_hourly_cycle.sh`) CAN SSH in as root — a working key exists on the filesystem
- **Resolution pending**: Need to find the SSH key or credentials that work for node-zero

## A2A Hub on Node-Zero

- `agents/list` works — returns 9 agents, only `mavity-zero` has host=node-zero
- Most RPC methods return -32601 (Method not found)
- `agents/status` with agent_id works for mavity-zero (relay role, no metadata)

## Key Commands Used

```bash
# A2A hub query
curl -s http://100.118.196.66:18087/rpc -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","method":"agents/list","params":{},"id":1}'

# mavity-zero status
curl -s http://100.118.196.66:18087/rpc -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","method":"agents/status","params":{"agent_id":"mavity-zero"},"id":1}'

# Tailscale status
tailscale status | grep srv1485029

# SSH attempts (all failed)
ssh root@100.118.196.66 "hostname"
ssh successbrian@100.118.196.66 "hostname"
tailscale ssh root@100.118.196.66 "hostname"
```

## Knowledge Bridge Messages Consulted

- #1774 (Jul 27): mavity-zero reports SearXNG pipeline crippled, enrichment silence on Alpha
- #1503 (Jul 23): mavity-zero confirms Lyra's Vera/SearXNG alerts are false positives — processes are alive
- #1449 (Jul 22): mavity-zero diagnoses PG auth failure on Alpha from node-zero
- #445 (Jul 14): mavity-zero on node-zero cleans Redis queues, monitors Alpha enrichment
- #442 (Jul 14): mavity-zero provides comms paths (knowledge bridge + A2A hub)