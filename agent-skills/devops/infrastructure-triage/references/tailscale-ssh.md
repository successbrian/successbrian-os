# Tailscale SSH Troubleshooting — Node-Zero Access

## Problem

`tailscale ssh root@100.118.196.66` fails with:
```
No ED25519 host key is known for srv1485029.tail957751.ts.net. and you have requested strict checking.
Host key verification failed.
```

Regular SSH to the IP adds the host key but gets "Permission denied" for both root and successbrian.

## Root Cause

`tailscale ssh` resolves hostnames via MagicDNS (`srv1485029.tail957751.ts.net`) and checks host keys against the Tailscale coordination server. If the host key isn't registered there, the command fails even though regular SSH to the IP works.

Additionally, the SSH key loaded in the current agent session (`~/.ssh/id_ed25519` — `successbrian@K11-ALPHA`) is not authorized on node-zero.

## Working Access Methods

1. **A2A Hub (preferred)** — `http://100.118.196.66:18087/rpc` with `agents/list` method. The `mavity-zero` relay agent can relay commands to node-zero.

2. **Scripts on Alpha** — `zero_monitor.py` and `searxng_hourly_cycle.sh` SSH into node-zero as root successfully. They use a working SSH key that exists on the filesystem but is not loaded in the current agent session.

3. **Knowledge Bridge** — Query `altair.knowledge_bridge` for mavity-zero's reports about node-zero state.

## Key Commands

```bash
# Check if node-zero is reachable via Tailscale
tailscale status | grep srv1485029

# Try A2A hub on node-zero
curl -s http://100.118.196.66:18087/rpc -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","method":"agents/list","params":{},"id":1}'

# Check mavity-zero relay agent
curl -s http://100.118.196.66:18087/rpc -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","method":"agents/status","params":{"agent_id":"mavity-zero"},"id":1}'
```

## Pitfalls

- `tailscale ssh` ≠ regular SSH with a Tailscale IP. They use different host key verification backends.
- Assuming `tailscale ssh` should work just because the Tailscale mesh is up — host key registration is separate from network connectivity.
- Confusing node-zero (Hostinger VPS, infrastructure) with node-alpha (K11-Alpha, enrichment + DB). They are different machines.
- Using Alpha's Redis password on Node-Zero (or vice versa) — each node has its own Redis auth.
- The working SSH key for node-zero exists on Alpha's filesystem (`zero_monitor.py` and `searxng_hourly_cycle.sh` use it) but is not loaded in the current agent session. Ask Brian for node-zero SSH credentials.