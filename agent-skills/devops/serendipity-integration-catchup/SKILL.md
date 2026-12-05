---
name: serendipity-integration-catchup
description: Recover serendipity digs the 24h integration window missed.
category: devops
tags: [serendipity, integration, catchup, orphaned-digs]
---

## Task delegation — the general law (Brian's ruling, 2026-12-05)

Every surface runs Sonic — heartbeats, chats, spun-up agents, wakeups, Telegram — and every Sonic process writes tasks instead of grinding inline: Sonic's job is to decompose, dispatch, integrate, and respond fast. This skill follows the canonical protocol in the `task-delegation` skill: when its work is substantive (multi-step research, extraction, enrichment, verification, bulk processing), decompose it into written tasks and route each by tier — Einstein (REAP via gamma-bus feeder packets) for judgment/deep verification, Sonic for the ~65K-context work only it can hold, Morpheus/Penny for lower-context bulk (32K windows, scaled horizontally) — write them through tools/sbos_common.py (penny_enqueue / morpheus_enqueue; build_reap_packet + dispatch_reap_packet for Einstein), collect the results from the queues, and integrate them in the Sonic turn.


# Serendipity Integration Catch-Up

## Problem

`ecosystem_integration.py process` filters digs by `completed_at > NOW() - INTERVAL '24 hours'`. Digs completed more than 24h ago are permanently invisible — no pipeline tasks, no knowledge bridge broadcast, no A2A notifications, and no catch-up mechanism.

**Confirmed live (Sep 18 2026)**: Dig #1 (completed Sep 16 23:49, "Gold mine near Yuma AZ") was ~44h old at next integration run. Never integrated — no KB entries, no public.tasks.

## Detection Query

```sql
SELECT mdd.id, mdd.dig_topic, mdd.completed_at, mdd.revenue_potential, mdd.dig_mode,
       sc.side_finding_title, sc.source_research_id
FROM altair.mini_deep_digs mdd
JOIN altair.serendipity_captures sc ON mdd.capture_id = sc.id
LEFT JOIN altair.knowledge_bridge kb ON kb.body::text LIKE '%"dig_id": ' || mdd.id || '%'
WHERE mdd.status = 'completed'
  AND mdd.completed_at <= NOW() - INTERVAL '24 hours'
  AND kb.id IS NULL
ORDER BY mdd.completed_at DESC;
```

## Catch-Up Procedure (per orphaned dig)

1. Run detection query — note dig IDs
2. For each dig, create pipeline tasks matching `ecosystem_integration.py process` logic:
   - Oliabo task: `task_type='oliabo_intel_review'`, priority 7 if revenue_potential in (high, medium), assigned_to='oliabo'
   - DealsDesk task: `task_type='dealsdesk_deal_review'`, priority 6 if dig_topic has hardware keywords (gpu, h100, gold, mining, etc.), assigned_to='dealsdesk'
   - Deep research: `task_type='deep_research_submit'`, priority 8 if revenue_potential in (high, medium) AND dig_mode='deep', assigned_to='altair'
3. Broadcast to knowledge_bridge: sender='altair_serendipity', target='all', subject='serendipity_intel_{mode}', body includes `"dig_id": {id}`
4. Notify relevant agents via A2A hub
5. Verify: re-run detection query — kb.id should now match

## Permanent Fix

Add `last_integrated_at TIMESTAMP NULL` column to `altair.mini_deep_digs`. After each successful integration, set `last_integrated_at = NOW()`. Change the integration filter to check this column instead of only time-based window.

## Related

- `serendipity-mini-dig` — dig execution (where the gap manifests)
- `serendipity-pipeline-verification` — pipeline health checks
- `serendipity-pipeline-maintenance` — maintenance and recovery