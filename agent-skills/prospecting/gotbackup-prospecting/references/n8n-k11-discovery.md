# n8n K11 Docker Discovery — Cycle #232

**Date:** 2026-08-11  
**Discovered by:** Altair during Got Backup Heartbeat #232

## The Discovery

After 21 cycles of "build n8n enrichment pipeline" with zero progress, a routine Docker check revealed that n8n is **already running** on K11-Alpha:

```
f8888b83d8ee   n8nio/n8n:latest     "tini -- /docker-ent…"   6 days ago   Up 6 days   0.0.0.0:5678->5678/tcp   n8n-fresno
148aace8b4c2   postgres:15-alpine   "docker-entrypoint.s…"   2 weeks ago  Up 2 weeks  5432/tcp                 n8n-db-fresno
```

## Container Details

| Container | Image | Port | Uptime | Purpose |
|-----------|-------|------|--------|---------|
| `n8n-fresno` | `n8nio/n8n:latest` | 5678 (host-mapped) | 6+ days | n8n workflow engine |
| `n8n-db-fresno` | `postgres:15-alpine` | 5432 (internal) | 2 weeks | n8n database storage |

## Health Check

```bash
curl -s http://localhost:5678/healthz
# Returns: {"status":"ok"}
```

## Authentication

The REST API requires authentication:
```bash
curl -s http://localhost:5678/rest/workflows -H "accept: application/json"
# Returns: {"status":"error","message":"Unauthorized"}
```

Existing workflows exist but need an auth token to inspect.

## What This Changes

- **BEFORE:** Barrier was "install n8n Community Edition on K11" — assumed no platform existed
- **AFTER:** Platform EXISTS and is HEALTHY — barrier shifted to "authenticate to n8n API and build enrichment workflows"
- The enrichment pipeline is no longer blocked on infrastructure — it's blocked on **configuration**

## Next Steps for Enrichment Pipeline

1. Obtain n8n admin API key (from n8n-fresno container or stored config)
2. Inventory existing workflows via authenticated REST API
3. Design enrichment workflow: FL lead DB → Apollo.io free tier email lookup → enriched lead export
4. Build and test workflow in n8n-fresno
5. Schedule automated enrichment runs

## Check Command for Future Cycles

```bash
docker ps --filter "name=n8n" --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
```

If n8n-fresno is running, enrichment pipeline can be configured — no install needed.
