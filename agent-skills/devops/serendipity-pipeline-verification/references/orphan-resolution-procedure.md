# Orphaned Capture Resolution Procedure

Session-specific detail for the serendipity-pipeline-verification skill.

## Production State Snapshot (Sep 17 2026)
- 40 captures (all completed), 38 digs (all completed), 100 rounds, 19 insights, 72 pipeline tasks
- 2 orphaned captures: IDs 7 (BLM gold claim, priority 7, oliabo-edina) and 8 (patent US 7,234,567, priority 6, dealsdesk)
- Last integration run: Sep 10 14:30 CDT
- Last scheduler log entries show "No pending captures" (all captures already completed)

## Orphan Detection Query
```sql
SELECT sc.id, sc.side_finding_title, sc.status, sc.priority,
       sc.source_research_id, sc.created_at, sc.completed_at,
       mdd.id as dig_id, mdd.status as dig_status
FROM altair.serendipity_captures sc
LEFT JOIN altair.mini_deep_digs mdd ON mdd.capture_id = sc.id
WHERE mdd.id IS NULL
ORDER BY sc.created_at DESC;
```

## Orphan Resolution Steps
1. Run orphan detection query against `ecosystem_central` database (captures table lives in ecosystem_central, confirmed by integration.py DB constant)
2. For each orphan with priority ≥ 6:
   - Insert `mini_deep_digs` record: `INSERT INTO altair.mini_deep_digs (capture_id, dig_topic, dig_mode, rounds_planned, status, started_at) VALUES (<id>, '<topic>', 'shallow', 2, 'pending', NOW())`
   - Run `python3 scripts/mini_deep_dig_runner.py run <new_dig_id> 1` then `2`
   - Run `python3 scripts/ecosystem_integration.py process` to feed through Oliabo/DealsDesk/A2A pipeline
3. For priority 4-5: flag for Brian's decision — may not warrant a full dig
4. Update `public.knowledge_bridge` with resolution status

## Scheduler Filter Behavior
- SHALLOW mode queries: `WHERE status = 'captured' AND priority >= 4 LIMIT 2`
- DEEP mode queries: `WHERE status = 'captured' AND priority >= 6 LIMIT 3`
- Captures stuck in any status other than 'captured' are invisible to the scheduler
- Once a capture reaches 'completed' without a dig, it requires manual intervention
