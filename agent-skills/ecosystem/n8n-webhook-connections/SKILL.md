---
name: ec2n-webhook-connections
title: Webhook connections required
description: Webhook nodes need explicit connections in n8n JSON
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# n8n-webhook-connections

When deploying n8n workflows with webhook/respondToWebhook nodes:

## CRITICAL: Connections Required

Every webhook node in the workflow JSON MUST have explicit `connections` pointing to its handler node. Without this, the workflow activates but webhook calls return empty 200 OK — no downstream execution.

## Example

```json
{
  "id": "webhook-open",
  "type": "n8n-nodes-base.webhook",
  "parameters": { "httpMethod": "GET", "path": "oliabo/wf1/track/open", "responseMode": "responseNode" },
  "connections": { "main": [[{"node": "Log Open", "type": "main", "index": 0}]] }
}
```

## Verification

```bash
curl -v http://localhost:5678/webhook/oliabo/wf1/track/open
# Should trigger full chain, not just empty 200
```

## Heartbeat Check
`/home/successbrian/scripts/check_oliabo_wf1.py` — reports ACTIVE status and whether webhook connections exist.
