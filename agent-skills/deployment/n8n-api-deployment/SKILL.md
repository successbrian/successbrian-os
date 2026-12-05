---
name: n8n-api-deployment
description: Deploy n8n workflows via Node Zero REST API
metadata:
  type: user
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# n8n API Deployment

Deploy and manage n8n workflows via REST API on Node Zero (srv1485029, 100.118.196.66). Bare-metal systemd + SQLite, port 5678.

## API Key

Location: `/root/.n8n/config` → `apiKey` field. Header: `X-N8N-API-KEY`.

```bash
ssh root@100.118.196.66 "cat /root/.n8n/config | jq -r .apiKey"
```

## Deploy Workflow via API

### Step 1: Build workflow JSON

Must be valid JSON. Minimum required fields: `name`, `nodes[]`, `connections{}`.

### Step 2: Strip read-only fields before POST

**PITFALL:** POST body must NOT include `active`, `meta`, or `settings` — n8n returns "request/body/active is read-only" or "request/body/meta is read-only". Strip these before uploading.

```bash
jq 'del(.active, .meta, .settings)' workflow.json | \
  curl -s -X POST -H 'X-N8N-API-KEY: <KEY>' \
    -H 'Content-Type: application/json' \
    -d @- http://localhost:5678/api/v1/workflows
```

### Step 3: Activate separately

```bash
curl -s -X POST -H 'X-N8N-API-KEY: <KEY>' \
  http://localhost:5678/api/v1/workflows/<id>/activate
```

**PITFALL:** Activation can fail with `"Cannot read properties of undefined (reading 'map')"`. Common causes:
- `respondToWebhook` nodes with `/` in `path` (e.g., `oliabo/track/open/:id`) — n8n cannot map these. **Fix:** Use a simple path like `oliabo/track/open` and capture IDs from `query` params instead (`$json.query.id`).
- `code` nodes with complex JS — validate syntax before upload.

### File transfer pattern

SSH into Node Zero first, then use `curl --data-binary @/tmp/workflow.json`. Do NOT pipe through SSH curl — `curl -d @-` reads from stdin but `@-` does not work through SSH pipes reliably.

## Verify Deployment

```bash
curl -s -H 'X-N8N-API-KEY: <KEY>' http://localhost:5678/api/v1/workflows | jq '.data[] | {id, name, active}'
curl -s -H 'X-N8N-API-KEY: <KEY>' http://localhost:5678/api/v1/workflows/<id> | jq '{name, active, nodes: (.nodes | length)}'
```

## Node Zero Specs

| Field | Value |
|-------|-------|
| Host | 100.118.196.66 |
| User | root |
| n8n port | 5678 |
| Health check | `curl http://localhost:5678/healthz` |
| Config | `/root/.n8n/config` |
| Database | `/root/.n8n/database.sqlite` (needs PRAGMAs: WAL, synchronous=NORMAL, busy_timeout=30000, cache_size=-32768, temp_store=MEMORY, mmap_size=268435456) |
| Project | `jIXEquePxSFPhJNv` |

## Common Patterns

### Route simple→HWQ, complex→n8n
Use an `if` node checking a field like `task_type`. Simple tasks POST to HWQ enqueue endpoint; complex tasks hit enrichment endpoints.

### Timezone-gated scheduling
Use `scheduleTrigger` with `cronExpression` + `timezone` (e.g., `"America/Chicago"`).

### Webhook tracking
Use GET webhooks returning redirects or images. Capture IDs from `$json.query.paramName` not URL path parameters.

## References

- `references/n8n-deployment-log.md` — session-specific deployment notes
