# n8n Workflow Patterns — Debugging & Deployment Notes (Aug 2026)

## Overview
This document captures hard-won patterns for deploying and debugging n8n workflows in the SBOS ecosystem, specifically the CEO Brain — Actionable Intel Trigger workflow.

## n8n Postgres Node Version Differences

### Version 1 (v1) — Legacy Format
Used by the working "Fresno Funnel" workflow.

**Update operation parameters:**
```json
{
  "operation": "update",
  "updateKey": "id",           // NOT "key"
  "table": "public.intel_buffer",
  "columns": "acknowledged:boolean,content:text",  // comma-separated string with type casting
  "returnFields": "*"
}
```

**Select operation parameters:**
```json
{
  "operation": "select",
  "table": "public.intel_buffer",
  "columns": "id,source_agent,target_agent,content,category,title,priority",
  "where": {"conditions": [{"leftValue": "acknowledged", "operation": "equal", "rightValue": false}]},
  "options": {"orderBy": "priority DESC, created_at ASC", "limit": 1}
}
```

**Credential reference:**
```json
"credentials": {"postgres": {"id": null, "name": "ecosystem_central"}}
```

### Version 2 (v2) — New Format (Resource Mapper)
**Update operation parameters (completely different):**
```json
{
  "operation": "update",
  "dataMode": "defineBelow",  // or "autoMapInputData"
  "columns": {
    "matchingColumns": ["id"],  // array
    "mappingMode": "defineBelow",
    "values": [{"column": "acknowledged", "value": "true"}, {"column": "content", "value": "..."}]
  }
}
```

**The error "Parameter 'Column to Match On' is required"** occurs when using v2 format without the required `columnToMatchOn` field (v2 < 2.2) or `columns.matchingColumns` (v2 >= 2.2).

## Credential Reference Patterns

### Working Pattern (from Fresno Funnel)
```json
"credentials": {"postgres": {"id": null, "name": "ecosystem_central"}}
```

### Non-Working Patterns
```json
// This fails with "Found credential with no ID"
"credentials": {"postgres": {"id": "kJX0CByMcRN3DFVI", "name": "ecosystem_central"}}

// This also fails
"credentials": {"postgres": {"id": None, "name": "ecosystem_central"}}
```

**Rule:** Use `id: null` (not string, not omitted) for credential references in workflow JSON.

## Workflow Version Management

n8n stores workflows in two tables:
- `workflow_entity` — current active version (has `versionId`, `activeVersionId`)
- `workflow_history` — immutable history of versions

**To deploy a new version:**
1. Generate new UUID for `versionId`
2. Insert into `workflow_history` with nodes, connections, metadata
3. Update `workflow_entity` with new nodes, connections, `versionId`, `activeVersionId`
4. Restart n8n container to pick up changes

```sql
-- Step 1: Insert history
INSERT INTO workflow_history ("workflowId", "versionId", "name", nodes, connections, "createdAt", "updatedAt", authors, autosaved, "nodeGroups")
VALUES ('WORKFLOW_ID', 'NEW_UUID', 'Workflow Name', nodes_json, connections_json, NOW(), NOW(), 'system', false, '[]'::json);

-- Step 2: Update entity
UPDATE workflow_entity 
SET nodes = nodes_json, connections = connections_json, "versionId" = 'NEW_UUID', "activeVersionId" = 'NEW_UUID', "updatedAt" = NOW()
WHERE id = 'WORKFLOW_ID';
```

## Connection Format

n8n expects connections as objects, not arrays of strings:

```json
// WRONG (causes "Destination node not found")
"Has Intel?": {"main": [["CEO Decide"], ["No Intel"]]}

// CORRECT
"Has Intel?": {"main": [[{"node": "CEO Decide", "type": "main", "index": 0}], [{"node": "No Intel", "type": "main", "index": 0}]]}
```

## Schedule Trigger

Use `minutes` interval with `minutesInterval`, NOT cronExpression:

```json
{
  "rule": {
    "interval": [{"field": "minutes", "minutesInterval": 5}]
  }
}
```

## Debugging Workflow Execution Errors

Check execution logs:
```bash
# Via docker
docker exec n8n-fresno tail -100 /home/node/.n8n/n8nEventLog.log

# Via n8n DB
SELECT * FROM execution_entity WHERE "workflowId" = 'WORKFLOW_ID' ORDER BY "startedAt" DESC LIMIT 5;
```

Common error patterns:
- "Invalid cron expression" → Use minutes interval instead
- "Parameter 'Column to Match On' is required" → Using v2 Postgres node without required fields
- "The operation 'select' is not supported!" → Using v1 node with v2 parameters
- "Found credential with no ID" → Credential reference format wrong
- "Destination node not found" → Connection format wrong

## CEO Brain Workflow Specifics

**Workflow ID:** `HSOuUVWR6odQ6RPN`
**Name:** `CEO Brain — Actionable Intel Trigger`
**Schedule:** Every 5 minutes
**Purpose:** Poll `intel_buffer` for unacknowledged intel → LLM decision (ACK/ESCALATE/DEFER/REJECT) → Update `intel_buffer` + write to `brian_decisions` if escalated

**Node Sequence:**
1. Schedule Trigger (5 min)
2. Fetch Unacked Intel (Postgres SELECT)
3. Has Intel? (IF node)
4. CEO Decide (HTTP Request to Kilo Gateway → NVIDIA 550B)
5. Parse Decision (Function)
6. Escalate? (IF node)
7. Write Escalation (Postgres INSERT to brian_decisions) — only if ESCALATE
8. ACK Intel (Postgres UPDATE intel_buffer)
9. No Intel (Function) — only if no intel

**Credential IDs:**
- `kJX0CByMcRN3DFVI` — ecosystem_central (Postgres)
- `kilo_gateway` — HTTP Header Auth for Kilo Gateway

## Deployment Checklist

- [ ] All Postgres nodes use `typeVersion: 1`
- [ ] Credential references use `{"id": null, "name": "credential_name"}`
- [ ] Connections use object format with `node`, `type`, `index`
- [ ] Schedule trigger uses minutes interval
- [ ] Workflow version incremented in both `workflow_history` and `workflow_entity`
- [ ] n8n container restarted after deployment
- [ ] Execution monitored for first 2-3 runs

## Additional Findings (Aug 19, 2026)

### HTTP Request Node JSON Body
Embedding `={{ $json.field }}` INSIDE a jsonBody string does not evaluate reliably — the literal `{{ $json.field }}` gets sent to the endpoint. The reliable pattern is to make the ENTIRE jsonBody a single expression:

```json
"sendBody": true,
"specifyBody": "json",
"jsonBody": "={{ JSON.stringify({ model: 'x', prompt: $json.prompt, stream: false }) }}"
```

### Code Node Sandbox Limitations
The Code node sandbox has NO `fetch` (`ReferenceError: fetch is not defined`) and NO `require`. Do HTTP calls with the HTTP Request node, not the Code node.

### n8n Container Has NO Python
The n8n container has NO Python (`Execute Command` can't run python3). The "run a Python script from n8n" idea fails here; use HTTP Request against a host-side endpoint instead.

### Extracting Real Error from Failed Execution
`execution_entity.status='error'` is unhelpful on its own. The message lives in `execution_data.data` as a FLATTENED array (self-referential index map). Grep for it:

```bash
docker exec n8n-db-fresno psql -U n8n -d n8n -tA -c \
  "SELECT data::text FROM execution_data WHERE \"executionId\" = '<id>';" \
  | grep -oE 'NodeOperationError[^\"]*|Failed query[^\"]{0,250}'
```

Failure causes, in order of likelihood: credential decryption → pg_hba/auth → SQL syntax (embedding raw LLM output in a query) → expression not evaluated.

### Gated LLM Trigger Pattern (Fire Only on Actionable Intel)
Schedule Trigger → PostgreSQL `executeQuery` (the GATE) → Code node (aggregate rows into one prompt) → HTTP Request node (LLM) → PostgreSQL `executeQuery` (acknowledge).

- The gate is the whole trick: `WHERE ... acknowledged = false` returns 0 rows when nothing is actionable, so the LLM node never runs and no free-tier credits burn on idle cycles.
- The ACK is a plain `UPDATE ... SET acknowledged = true`. Do NOT embed the LLM's raw response in the SQL — its apostrophes/quotes break the query (the #1 cause of `Syntax error at line 1 near`). Keep the decision in execution history, or write it back with a parameterized insert.

### pg_hba Append Pitfall (No Trailing Newline)
`pg_hba.conf` may end WITHOUT a trailing newline. `echo '...' | sudo tee -a` then concatenates the new rule onto the last line (`...scram-sha-256host all all 172.16...`), breaking BOTH rules. After appending, `tail -3` to verify the last line is intact and the new rule is on its own line before `systemctl reload postgresql`.

### Credential Decryption Failure: "wrong final block length"
If `N8N_ENCRYPTION_KEY` is NOT pinned, n8n generates a key and stores it in `~/.n8n/config`. A container RECREATE (not a plain restart) can lose/change that key, and every credential then fails at `ExecuteContext._getCredentials` with `error:1C80006B:Provider routines::wrong final block length`. The credential is unusable; recreate it via the API (re-encrypts under the current key) and swap its new id into the workflow nodes. Pin `N8N_ENCRYPTION_KEY` to a fixed value to prevent recurrence.