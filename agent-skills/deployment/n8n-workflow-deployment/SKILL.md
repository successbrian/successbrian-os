---
name: n8n-workflow-deployment
title: Deploy n8n workflows on Node Zero
description: Deploy activate troubleshoot n8n workflows via Node Zero API
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# n8n-workflow-deployment

Deploying n8n workflows on Node Zero (srv1485029, 100.118.196.66) — bare-metal systemd + SQLite, port 5678.

## Deployment Pattern

```bash
curl -X POST -H "X-N8N-API-KEY: $N8N_API_KEY" \
  -H "Content-Type: application/json" \
  --data-binary @workflow.json \
  http://localhost:5678/api/v1/workflows

curl -X POST -H "X-N8N-API-KEY: $N8N_API_KEY" \
  http://localhost:5678/api/v1/workflows/{id}/activate
```

## respondToWebhook Workflows (CRITICAL)

Webhook nodes WITHOUT explicit connections in JSON activate silently but fail to execute. Always add connections to handler nodes.

### Fix Pattern
Every webhook node in the workflow JSON MUST have explicit `connections` pointing to its handler node. Without this, webhook calls return empty 200 OK — no downstream execution.

### Verification
After activation, test: `curl -v http://localhost:5678/webhook/{path}` — should trigger full chain.

## Activation Troubleshooting

| Error | Fix |
|-------|-----|
| "request/body/active is read-only" | Simplify node config |
| "Cannot read properties of undefined (reading 'map')" | Add connections to webhook nodes |
| Unauthorized | Check /root/.n8n/config for correct key |
| ECONNREFUSED on downstream | Deploy backend service first |

## SQLite PRAGMAs (persist after n8n start)
✅ journal_mode=WAL, busy_timeout=30000, mmap_size=268435456
❌ synchronous, cache_size, temp_store — overwritten on restart

## API Key Location
`/root/.n8n/config` on Node Zero. Heartbeat check: `/home/successbrian/scripts/check_oliabo_wf1.py`

## One n8n Instance Rule
ONLY ONE on Node Zero. Bare-metal systemd + SQLite. No Docker. No duplicates.
