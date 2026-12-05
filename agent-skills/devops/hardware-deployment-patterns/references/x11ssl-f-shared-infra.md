# X11SSL-F Shared Infrastructure Layer — Deployment Notes

## Role
Shared ecosystem infrastructure layer — everything used by more than one domain/agent lives here.

## Anchor Workload
- **Penny** (LLM inference VM): 4 vCPUs, 14 GB RAM, 24/7, last to shut down
- Proxmox CPU passthrough (Type=host), no ballooning

## Shared Infrastructure Services (LXC)
| Service | Purpose | Resource Estimate |
|---------|---------|-------------------|
| n8n | Workflow automation | ~200 MB RAM |
| SearXNG | Search aggregator | ~300 MB RAM |
| PostgreSQL+pgvector | Database backbone | ~512 MB RAM |
| Nginx/Tailscale | Reverse proxy / VPN | ~100 MB RAM |
| Redis | Caching/message queue | ~200 MB RAM |
| A2A Hub | Agent communication | ~200 MB RAM |
| LiteLLM | LLM routing/proxy | ~300 MB RAM |

Combined LXC overhead: <512 MB RAM

## Host Services (not in LXC)
- Redis (host-level)
- A2A Hub (host-level)
- LiteLLM (host-level)

## Agents (running on Node Echo, not infrastructure services)
- Mavity — Hermes agent (host)
- Lyra — custom watchdog (host)

## NOT on This Machine
- Entire DealsDesk agent (all sub-agents, code, non-shared resources) → Precision 3620 tower
- AnythingLLM → Precision 3620 tower

## Resource Budget
| Resource | Total | Penny | Shared Infra | Free |
|----------|-------|-------|--------------|------|
| CPU threads | 8 | 4 vCPUs | ~2-3 threads | ~1-2 threads |
| RAM | 64 GB | 14 GB | ~2-3 GB | ~45-47 GB |
| Storage | 1 TB | ~30 GB | ~10 GB | ~960 GB |

## Key Constraint
4 CPU threads for all host-level services is tight. If LiteLLM or A2A Hub become CPU-bound, consider moving them to LXC containers to isolate resource usage.