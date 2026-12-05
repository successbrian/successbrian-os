# PostgreSQL Scaling Architecture — July 2026
> Gemini Round 6 findings. Database scaling for multi-agent ecosystem.

## Replication Strategy: Streaming (Physical)
- Simpler setup than logical — built-in, native PostgreSQL
- Block-level WAL streaming, resilient to network drops
- Replicas are strictly read-only
- Automatic re-sync from last checkpoint after network restore
- Logical replication only for cross-version migration or selective tables

## Connection Pooling: PgBouncer — Deploy IMMEDIATELY
- Threshold: 20-30 persistent connections
- We have 4 agents + 8 Qwen workers + reports + health checks → already at threshold
- Use Transaction Pooling mode — multiplexes hundreds of incoming onto 10-15 DB connections
- Each PostgreSQL connection = ~10MB RAM dedicated process — adds up fast

## Live Migration: Logical Replication Cutover (not pg_dump)
1. Provision new primary node
2. Set up logical replication from old → new
3. Sync in background (zero impact on live ops)
4. Stop app for 10-30 seconds, ensure last transaction finishes
5. Repoint connection strings to new primary
- **NEVER use pg_dump/pg_restore on 50GB+ live data — instant timeout**

## Storage: Ext4 + Dedicated NVMe WAL (not ZFS)
- ZFS adds write amplification and ARC tuning complexity
- Ext4 on NVMe is simpler, faster for homelab DB workloads
- Dedicated NVMe for WAL = single biggest PostgreSQL performance boost
- Spindle drives for cold storage only (backups, logs, archives)

## Read Routing: PgPool-II Proxy (no code changes)
- Place proxy between agents and database
- Single connection string → proxy inspects query type
  - SELECT → routes to replica
  - INSERT/UPDATE/DELETE → routes to primary
- No script rewrites needed — proxy handles it

## Hardware Separation: DB ≠ Inference
- R730 = DEDICATED PostgreSQL server (streaming replica)
- Mini PC fleet = ALL inference workloads
- LLM inference saturates memory bandwidth → WAL-apply lags if co-located
- "Resource war" if both on same machine → replica falls out of sync

## Two-Connection Pattern (Python agents)
Alternative to proxy:
```python
PRIMARY_DB = connect(host='alpha', ...)   # writes
REPLICA_DB = connect(host='r730', ...)     # reads
# Reports, analytics, dreams → REPLICA
# Closers, enrichment writes → PRIMARY
```
