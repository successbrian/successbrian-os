# n8n Postgres + Docker Debugging Notes (Aug 2026)

## IMPORTANT — RUNTIME CORRECTION (Sep 2026)

**This document describes the Docker/Postgres n8n architecture that DOES NOT EXIST on Node Zero. The actual n8n on Node Zero (srv1485029, 100.118.196.66) runs as a bare-metal systemd service using SQLite at /root/.n8n/database.sqlite. This Docker architecture may exist on Alpha SBOS (100.118.53.47) but has not been verified from Node Zero.**

**Node Zero n8n is a bare-metal systemd service using SQLite at `/root/.n8n/database.sqlite`.** Do not use Docker commands or Postgres connection strings when working with n8n on Node Zero.

To verify n8n on Node Zero:
```bash
ssh root@100.118.196.66
systemctl status n8n.service
sqlite3 /root/.n8n/database.sqlite "SELECT id,name,active FROM workflow_entity;"
```

## Overview
This document captures hard-won patterns for debugging n8n workflows running in Docker with Postgres backend. **Applies to Alpha SBOS (100.118.53.47) n8n-fresno instance, NOT Node Zero. Node Zero runs bare-metal SQLite n8n.**

## Architecture

```
n8n-fresno (Docker container) ── Docker network ── n8n-db-fresno (Postgres container)
```

**Docker Network:** `successbrian_n8n-network` (bridge)
- n8n-db-fresno IP: `172.19.0.2`
- n8n-fresno connects to Postgres at `n8n-db:5432` (internal DNS)

**Postgres Credentials (in n8n DB):**
- Database: `n8n`
- User: `n8n`
- Password: `n8n_password`
- Encryption Key: `j3GZUDWse3qVKZWwmRN9CG9IHfRpXzaw` (from `/home/node/.n8n/config`)

## Connecting to n8n Postgres from Host

The Postgres port is NOT published to host. Connect via Docker network IP:

```bash
# From host
PGPASSWORD=your-password-here psql -h 172.19.0.2 -U n8n -d n8n

# From inside n8n-fresno container (no psql installed by default)
docker exec n8n-fresno sh -c "apk add --no-cache postgresql-client && PGPASSWORD='n8n_password' psql -h n8n-db -U n8n -d n8n"
```

## n8n DB Schema (Postgres backend)

Key tables for workflow management:
- `workflow_entity` — main workflows (nodes, connections, active, versionId, activeVersionId)
- `workflow_history` — immutable version history
- `credentials_entity` — encrypted credentials (data column is encrypted with encryptionKey)
- `execution_entity` — workflow execution logs
- `user_api_keys` — API keys with scopes

## Credential Encryption

Credentials in `credentials_entity.data` are encrypted with the n8n encryption key. The format:
- Encrypted: `U2FsdGVkX1/...` (OpenSSL salted)
- Decrypted (for people_unified): `{"host":"100.118.53.47","port":5432,"database":"people_unified","user":"memory_writer","password":"***","ssl":false}`

**To update a credential without n8n UI:**
```sql
-- Direct SQL update (works if you know the plaintext format)
UPDATE credentials_entity 
SET data = '{"host":"100.118.53.47","port":5432,"database":"ecosystem_central","user":"gamma_fleet","password":"gamma_access_2026","ssl":false}' 
WHERE name = 'ecosystem_central';
```

**Note:** This works because n8n decrypts on read and compares plaintext. The encrypted format is only for storage.

## Workflow Deployment via Direct DB Insert

### Workflow Tables
```sql
-- workflow_entity: nodes (json), connections (json), versionId, activeVersionId
-- workflow_history: versionId (PK), workflowId, nodes, connections, name, createdAt, updatedAt
```

### Deploy New Version
```python
import uuid, psycopg2, json

new_version_id = str(uuid.uuid4())
workflow_id = 'HSOuUVWR6odQ6RPN'

# 1. Insert into workflow_history
cur.execute("""
    INSERT INTO workflow_history ("workflowId", "versionId", "name", nodes, connections, "createdAt", "updatedAt", authors, autosaved, "nodeGroups")
    VALUES (%s, %s, %s, %s, %s, NOW(), NOW(), 'system', false, '[]'::json)
""", (workflow_id, new_version_id, 'Workflow Name', nodes_json, connections_json))

# 2. Update workflow_entity
cur.execute("""
    UPDATE workflow_entity 
    SET nodes = %s, connections = %s, "versionId" = %s, "activeVersionId" = %s, "updatedAt" = NOW()
    WHERE id = %s
""", (nodes_json, connections_json, new_version_id, new_version_id, workflow_id))
```

### Credential References in Workflow JSON

**Working pattern (from Fresno Funnel):**
```json
"credentials": {"postgres": {"id": null, "name": "ecosystem_central"}}
```

**Failing patterns:**
```json
// "Found credential with no ID"
{"id": "kJX0CByMcRN3DFVI", "name": "ecosystem_central"}

// Also fails
{"id": None, "name": "ecosystem_central"}
```

**Rule:** Use `"id": null` (JSON null, not string, not omitted) for credential references.

## Postgres Node Version Differences

### Version 1 (v1) — Legacy Format (WORKS)
Used by working "Fresno Funnel" workflow.

```json
{
  "operation": "select",
  "table": "public.intel_buffer",
  "columns": "id,source_agent,target_agent,content,category,title,priority",
  "where": {"conditions": [{"leftValue": "acknowledged", "operation": "equal", "rightValue": false}]},
  "options": {"orderBy": "priority DESC, created_at ASC", "limit": 1}
}
```

```json
{
  "operation": "update",
  "updateKey": "id",           // NOT "key"
  "table": "public.intel_buffer",
  "columns": "acknowledged:boolean,content:text",
  "returnFields": "*"
}
```

### Version 2 (v2) — New Format (Resource Mapper)
**Completely different parameter structure:**
```json
{
  "operation": "update",
  "dataMode": "defineBelow",
  "columns": {
    "matchingColumns": ["id"],
    "mappingMode": "defineBelow",
    "values": [{"column": "acknowledged", "value": "true"}]
  }
}
```

**Error: "Parameter 'Column to Match On' is required"** → Using v2 format without required fields.

**Error: "The operation 'select' is not supported!"** → Using v1 node with v2 parameters.

**Rule:** Use `typeVersion: 1` for all Postgres nodes to match working Fresno Funnel workflow.

## Schedule Trigger

**Use minutes interval, NOT cronExpression:**

```json
{
  "rule": {
    "interval": [{"field": "minutes", "minutesInterval": 5}]
  }
}
```

**Error: "Invalid cron expression"** → n8n schedule trigger doesn't accept cronExpression in this version.

## Connection Format

**WRONG (causes "Destination node not found"):**
```json
"Has Intel?": {"main": [["CEO Decide"], ["No Intel"]]}
```

**CORRECT:**
```json
"Has Intel?": {"main": [[{"node": "CEO Decide", "type": "main", "index": 0}], [{"node": "No Intel", "type": "main", "index": 0}]]}
```

## n8n Event Logs

```bash
docker exec n8n-fresno tail -100 /home/node/.n8n/n8nEventLog.log
```

Key events:
- `n8n.workflow.started` — workflow triggered
- `n8n.node.started` / `n8n.node.finished` — node execution
- `n8n.workflow.success` / `n8n.workflow.failed` — workflow completion
- `n8n.audit.workflow.activated` — workflow activated on startup

## Debugging Workflow Execution

```bash
# Check recent executions
PGPASSWORD=your-password-here psql -h 172.19.0.2 -U n8n -d n8n -c "
SELECT id, \"workflowId\", status, \"startedAt\", \"workflowVersionId\" 
FROM execution_entity 
WHERE \"workflowId\" = 'HSOuUVWR6odQ6RPN' 
ORDER BY \"startedAt\" DESC LIMIT 5;"

# Check execution error details
docker exec n8n-fresno tail -100 /home/node/.n8n/n8nEventLog.log | grep -A20 "executionId\":\"<ID>"
```

## Common Errors & Fixes

| Error | Cause | Fix |
|-------|-------|-----|
| "Invalid cron expression" | Using cronExpression in schedule trigger | Use minutes interval with `minutesInterval` |
| "Parameter 'Column to Match On' is required" | Using v2 Postgres update node | Use `typeVersion: 1` with `updateKey` |
| "The operation 'select' is not supported!" | Using v1 node with v2 parameters | Use `typeVersion: 1` with string `columns` |
| "Found credential with no ID" | Wrong credential reference format | Use `{"id": null, "name": "cred_name"}` |
| "Destination node not found" | Wrong connection format | Use object format with `node`, `type`, `index` |
| "The operation 'update' is not supported!" | Wrong Postgres node typeVersion | Use `typeVersion: 1` |

## CEO Brain Workflow Specific Debugging

**Workflow ID:** `HSOuUVWR6odQ6RPN`
**Schedule:** Every 5 minutes via minutes interval
**Credential:** `kJX0CByMcRN3DFVI` (ecosystem_central)
**Target DB:** `ecosystem_central` on `100.118.53.47:5432` (via host.docker.internal or Docker network) **— THIS IS ALPHA SBOS, NOT NODE ZERO**

**Node Chain:**
1. Schedule Trigger (minutes, 5)
2. Fetch Unacked Intel (Postgres SELECT, v1)
3. Has Intel? (IF)
4. CEO Decide (HTTP Request → Kilo Gateway :11436)
5. Parse Decision (Function)
6. Escalate? (IF)
7. Write Escalation (Postgres INSERT, v1)
8. ACK Intel (Postgres UPDATE, v1)
9. No Intel (Function)

## Docker Commands

```bash
# Restart n8n
docker restart n8n-fresno

# View logs
docker logs n8n-fresno --tail 50

# Check container status
docker ps | grep n8n

# Get n8n DB IP
docker network inspect successbrian_n8n-network | grep -A5 "n8n-db"
```

## Port Mapping

- n8n-web UI: `localhost:5678` (published)
- n8n Postgres: `172.19.0.2:5432` (NOT published, Docker network only)
- Kilo Gateway: `host.docker.internal:11436` (from n8n container to host)

## Verification Checklist After Deployment

- [ ] Workflow activated: `Activated workflow "CEO Brain — Actionable Intel Trigger"`
- [ ] No "Parameter 'Column to Match On' is required" errors
- [ ] First execution appears in `execution_entity` within 5 minutes
- [ ] Execution status: `success` (not `error`)
- [ ] intel_buffer row updated: `acknowledged = true` with CEO decision appended
- [ ] brian_decisions row inserted if ESCALATE decision
