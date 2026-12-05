# Hardware Node Map

Critical: always CHECK node status via `altair.node_heartbeat`, never hardcode "offline."

## Fleet

| Node | CPU | RAM | Role | Tailscale IP | Status |
|------|-----|-----|------|-------------|--------|
| **K11-Alpha** | Ryzen 9 8945HS, 8c/16t | 96GB DDR5 5600 | Agent hub, light training, PostgreSQL | 100.118.53.47 | Online |
| **K11-Bravo** | Ryzen 9 8945HS, 8c/16t | 96GB DDR5 | Training/inference only (no agents) | TBD | Arrives ~Jul 4 |
| **Gamma** | AMD Epyc, 64c | ~125GB | Heavy training, CPU inference, OpenClaw agents | CHECK STATUS | Comes and goes |
| **EPYC 7001P** | AMD EPYC | 128GB DDR4 | Inference server (GGUF) | TBD | One per month, arrives mid-Jul |
| **Node Zero** | VPS, 4c | 15GB | A2A hub (port 18087), SearXNG (port 8888), N8N | 100.118.196.66 | Online |
| **Foxtrot4** | VPS | unknown | Scrapers | 100.74.113.109 | SSH dead |

## Critical Rules

1. **Never hardcode Gamma as "offline."** Always query `altair.node_heartbeat` before routing decisions.
2. **Never route heavy compute to Zero.** 4c/15GB VPS — it's a messaging hub, not a training node.
3. **Gamma is inbound-isolated.** Nobody can SSH into Gamma from outside. Gamma can SSH to Alpha and Zero.
4. **Gamma has 100+ InstantlyClaw clients sharing the `node` user.** Nothing on Gamma's filesystem is private.
5. **Always verify node specs before acting.** Brian corrected Gamma specs (64c, 125GB) vs Node Zero (4c, 15GB) — these are different machines.
