# Cross-Node Access — Node-Zero SSH (Aug 10, 2026)

## Node-Zero (srv1485029)

- **Tailscale IP:** 100.118.196.66
- **Tailscale hostname:** srv1485029.tail957751.ts.net
- **Role:** A2A Hub (port 18087) + SearXNG (port 8888) + Mavity-Zero agent
- **SSH key:** `~/.ssh/altair_nodezero` (generated for altair@node-zero)
- **SSH user:** `root` (key-based auth works; successbrian and altair users fail)

### Working SSH command

```bash
ssh -i ~/.ssh/altair_nodezero -o StrictHostKeyChecking=accept-new root@srv1485029.tail957751.ts.net "command"
```

### Pitfalls

- `tailscale ssh srv1485029` fails — host key verification
- `ssh successbrian@srv1485029...` fails — permission denied
- `ssh altair@srv1485029...` fails — permission denied
- Only `root` with the altair_nodezero key works
- Node-zero's public key fingerprint: `ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIHznPPEQgfezt2Cu8p9fqlgNFmYVXzczzb6sVSC9k6MU altair@node-zero`

## What's on Node-Zero

- A2A Hub: port 18087, server "node-zero-a2a", version 3.0.0
- SearXNG: port 8888
- Mavity-Zero agent (mavity-zero on A2A)
- DealsDesk scrapers: eBay, Craigslist, X/Twitter deal scraper
- No AnythingLLM (port 3001 not responding)
- Node-zero heartbeat TTL: 300s

## Cross-Machine A2A

All agents communicate via A2A hub at `http://100.118.196.66:18087/`. Messages are JSON-RPC 2.0. The hub auto-routes messages between agents. Queue delivery for offline agents.
