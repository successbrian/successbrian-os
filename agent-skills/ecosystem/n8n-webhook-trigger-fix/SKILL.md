---
name: n8n-webhook-trigger-fix
title: Fix n8n webhook trigger connections
description: RespondToWebhook nodes need explicit connections in JSON
version: 1.0.0
author: Altair
license: MIT
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# n8n-webhook-trigger-fix

When deploying n8n workflows with `respondToWebhook` nodes (tracking endpoints, webhook receivers): webhook nodes WITHOUT explicit `connections` in the workflow JSON may **activate silently but fail to execute**.

## The Problem

n8n activates the workflow without error, but HTTP calls to the webhook endpoint return empty 200 OK — no downstream nodes fire.

## The Fix

Every webhook node in the workflow JSON MUST have explicit connections pointing to its handler node:

```json
{
  "id": "webhook-open",
  "type": "n8n-nodes-base.webhook",
  "parameters": { "responseMode": "responseNode" },
  "connections": { "main": [[{"node": "Log Open", "type": "main", "index": 0}]] }
}
```

## Verification

```bash
curl -v http://node-zero:5678/webhook/path
# Should trigger full chain, not just empty 200
```

## Related
- Skill: `n8n-workflow-deployment`
- Heartbeat: `/home/successbrian/scripts/check_oliabo_wf1.py`
