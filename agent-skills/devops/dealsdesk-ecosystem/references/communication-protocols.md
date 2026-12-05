# Altair ↔ DealsDesk Communication Protocols

## Overview

Altair (K11 Alpha) and DealsDesk communicate via 4 primary methods,
each with automatic failover. All methods are tested and operational.

## Communication Methods

| Method | Protocol | Endpoint | Service |
|--------|----------|----------|---------|
| A2A Hub | JSON-RPC 2.0 | `http://127.0.0.1:18087` | `a2a-hub.service` |
| Redis Pub/Sub | Pub/Sub | `127.0.0.1:6379` | `redis-bridge.service` |
| PostgreSQL Outbox | SQL | `ecosystem_central` | `pg-outbox-bridge.service` |
| File Exchange | JSON files | `~/.hermes/profiles/*/shared-specs/` | On-demand |

## Failover Chain

A2A Hub → Redis → PostgreSQL → File-Based

Each method automatically falls back to the next if unreachable.

## Key Scripts

| Script | Purpose | Path |
|--------|---------|------|
| `a2a_hub.py` | A2A Hub server (JSON-RPC) | `/home/successbrian/scripts/a2a_hub.py` |
| `redis_bridge.py` | Redis Pub/Sub bridge | `/home/successbrian/scripts/redis_bridge.py` |
| `pg_outbox_bridge.py` | PostgreSQL outbox bridge | `/home/successbrian/scripts/pg_outbox_bridge.py` |
| `shared_spec_exchange.py` | File-based spec exchange | `/home/successbrian/scripts/shared_spec_exchange.py` |

## A2A Hub Deployment (Local K11 Alpha)

The A2A Hub is deployed locally on K11 Alpha at `127.0.0.1:18087`,
replacing the Node Zero hub at `100.118.196.66:18087` which is being
decommissioned.

### Registration

Both Altair and DealsDesk are registered on the local hub:
- `altair` — role: orchestrator
- `dealsdesk` — role: deals-hunter

### Verification

```bash
# Check hub health
curl -s http://127.0.0.1:18087/health

# Check registered agents
curl -s -X POST http://127.0.0.1:18087 -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","method":"agents/list","params":{},"id":1}'
```

## DealsDesk Config

`/home/dealsdesk/config/dealsdesk.yaml` — A2A_HUB points to `127.0.0.1:18087`.

## Bridge Services

| Service | Status |
|---------|--------|
| `a2a-hub.service` | Active |
| `redis-bridge.service` | Active |
| `pg-outbox-bridge.service` | Active |

## Machine Registry

| Machine | DB Entry | Status |
|---------|----------|--------|
| Precision 3620 (P3620) | foxtrot_nodes | online |
| Node Echo (NEcho) | foxtrot_nodes | building |
| K11 Alpha | build_instances ID 8 | DEPLOYED |
| K11 Bravo | build_instances ID 9 | PARTS_RECEIVED |
| M1 Mac Mini | foxtrot_nodes ID 8 | building |
| F4 (Dell OptiPlex) | foxtrot_nodes | offline (37 days) |

## DealsDesk Reference Doc

DealsDesk maintains a comprehensive database reference at:
`/home/dealsdesk/altair_db_reference.md`

This doc contains connection details, schema info, and all 15+ tables
with descriptions. Altair can query the database directly using the
connection details in that doc.