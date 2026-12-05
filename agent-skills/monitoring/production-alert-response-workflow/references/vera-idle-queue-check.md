# Vera Idle vs Stuck — Quick Queue Check

Use this pattern to confirm Vera is IDLE (not stuck) before deciding on restart actions.

**Query** (ecosystem_central DB):
```sql
-- Vera-specific pending tasks (0 = idle, no work to do)
SELECT count(*) FROM ecosystem_central.pipeline.tasks
WHERE task_type='vera_enrich' AND status='pending';

-- Full queue composition (context for why Vera is starved)
SELECT task_type, status, count(*) FROM ecosystem_central.pipeline.tasks
GROUP BY task_type, status ORDER BY task_type, status;
```

**Sep 19 03:52 CDT sample output (Vera idle):**
```
task_type               | status   | count
------------------------+----------+------
ai_routed_task          | pending  | 711
knowledge_bridge_routine| pending  | 109
unanswered_question     | pending  | 555
(dozens of other types) |          |
vera_enrich             | pending  | 0    <-- zero, Vera is idle
```

**Interpretation:** When pipeline.tasks has 1400+ pending tasks but 0 are vera_enrich,
Vera is IDLE (starved of upstream task creation), NOT stuck. HUP or systemd restart
is futile — no work exists for the worker. Root cause is upstream task creation
failure, not Vera process health. See main skill pitfall "Worker idle vs stuck."
