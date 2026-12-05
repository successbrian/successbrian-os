# Oliabo WF1 n8n Workflow Activation Fix — Sep 14 2026

## Problem
Workflow created successfully via REST API but activation FAILED with:
```
There was a problem activating the workflow: "Cannot read properties of undefined (reading 'map')"
```

## Root Cause
n8n v2.x activation fails when a workflow contains `n8n-nodes-base.respondToWebhook` return nodes (returning binary content like 1x1 GIF pixel, or 302 redirects) **paired with** `n8n-nodes-base.webhook` trigger nodes.

**Confirmed working:** MSV Queue Manager (`lmWgKFv8yrQdpnSA`) — uses webhook triggers + HTTP Request nodes, no `respondToWebhook` → ACTIVATED fine.

**Confirmed failing:** Oliabo WF1 (`syDmyKVei9VFBMAK`) — uses webhook triggers + `respondToWebhook` for pixel/click return → activation FAILED.

## Fix Applied

### 1. Webhook Path Uniqueness
Changed webhook paths from `/oliabo/track/open` to `/oliabo/wf1/track/open` to avoid conflicts with other Oliabo workflows.

### 2. respondToWebhook Node Simplification
- **return-pixel (1x1 GIF):** `responseBody` set to static base64 GIF (no template expressions)
- **redirect (302):** `responseHeaders.Location` uses simple template `={{ $json.query.url }}` only

### 3. Connection Structure
Fixed webhook connections to properly chain:
```
Open Tracking (webhook) → Log Open (httpRequest) → 1x1 Pixel (respondToWebhook)
Click Tracking (webhook) → Log Click + Redirect (httpRequest) → 302 Redirect (respondToWebhook)
```

### 4. Node Type Versions
- Webhook nodes: `typeVersion: 1` (not 2.1)
- respondToWebhook nodes: `typeVersion: 1` (not 2.1)

### 5. Deployment Pattern
```bash
# Create workflow (omit active, meta, settings — read-only fields)
cat /tmp/workflow.json | curl -s -X POST \
  -H 'X-N8N-API-KEY: <key>' \
  -H 'Content-Type: application/json' \
  --data-binary @- \
  http://localhost:5678/api/v1/workflows

# Activate workflow
curl -s -X POST \
  -H 'X-N8N-API-KEY: <key>' \
  http://localhost:5678/api/v1/workflows/{id}/activate
```

### 6. Deactivate Conflicting Workflows First
If webhook path conflict persists, deactivate old workflow before activating new:
```bash
curl -X POST -H 'X-N8N-API-KEY: <key>' \
  http://localhost:5678/api/v1/workflows/{old_id}/deactivate
```

## Verification Checklist
- [ ] Workflow creates with `active: false`
- [ ] Activation via `/activate` endpoint returns `active: true`
- [ ] `activeVersion.connections` shows webhook → handler → respondToWebhook chain
- [ ] Webhook endpoints return expected content (GIF for open, 302 for click)
- [ ] Execution status shows `success` not `error`

## Current Status (Sep 14 2026)
- **Workflow ID:** `FMQ3c23k52QX5aZy` (active)
- **Webhook paths:** `/webhook/oliabo/wf1/track/open`, `/webhook/oliabo/wf1/track/click`
- **Backend:** FastAPI at `100.118.53.47:8000/oliabo/funnel/event` returns `ECONNREFUSED` — needs deployment
- **Health check cron:** `oliabo-wf1-health-check` (every 15 min, script: `check_oliabo_wf1.py`)

## Files
- Fixed workflow JSON: `/home/successbrian/oliabo-wf1-fixed.json`
- Health check script: `/home/successbrian/scripts/check_oliabo_wf1.py` → `~/.hermes/scripts/check_oliabo_wf1.py`