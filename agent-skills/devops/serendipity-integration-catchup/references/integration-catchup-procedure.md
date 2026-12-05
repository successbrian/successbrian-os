# Integration Catch-Up Procedure

**Discovered**: Sep 18 2026 — confirmed data loss gap in 24h integration window.

## Problem

`ecosystem_integration.py process` filters digs by `completed_at > NOW() - INTERVAL '24 hours'`. Any dig completed more than 24h ago is permanently invisible — no pipeline tasks, no knowledge bridge broadcast, no A2A notifications, no catch-up.

**Live example**: Dig #1 completed Sep 16 23:49 (~44h old at next run) was never integrated. No trace in knowledge_bridge, no tasks in public.tasks.

## Detection Query

```sql
SELECT mdd.id, mdd.dig_topic, mdd.completed_at, mdd.revenue_potential,
       sc.side_finding_title, sc.source_research_id
FROM altair.mini_deep_digs mdd
JOIN altair.serendipity_captures sc ON mdd.capture_id = sc.id
LEFT JOIN altair.knowledge_bridge kb ON kb.body::text LIKE '%"dig_id": ' || mdd.id || '%'
WHERE mdd.status = 'completed'
  AND mdd.completed_at <= NOW() - INTERVAL '24 hours'
  AND kb.id IS NULL
ORDER BY mdd.completed_at DESC;
```

## Catch-Up Steps (per orphaned dig)

1. Run detection query — note dig IDs
2. Create pipeline tasks manually:
   - Oliabo: `task_type='oliabo_intel_review'`, priority 7 if revenue_potential in (high, medium)
   - DealsDesk: `task_type='dealsdesk_deal_review'`, priority 6 if topic has hardware keywords
   - Deep research: `task_type='deep_research_submit'`, priority 8 if revenue_potential in (high, medium) AND dig_mode='deep'
3. Broadcast to knowledge_bridge: subject `serendipity_intel_{mode}`, body includes `"dig_id": {id}`
4. Notify relevant agents via A2A
5. Verify: re-run detection query — kb.id should now match

## Permanent Fix

Add `last_integrated_at TIMESTAMP NULL` column to `altair.mini_deep_digs`. Update after each successful integration. Change filter to:
```sql
WHERE mdd.status = 'completed'
  AND (mdd.last_integrated_at IS NULL OR mdd.completed_at > NOW() - INTERVAL '24 hours')
```