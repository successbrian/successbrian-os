# Collaboration Monitor Enhancement (Jun 27 2026)

## Added Metrics

The collaboration_monitor.py was enhanced to include `qwen36_tasks_pending` count:

```python
# Added to get_pipeline_stats()
"SELECT COUNT(*) FROM people.tasks WHERE task_type='qwen3.6_task' AND status='pending';\n"
```

## New Bottleneck Threshold

Added to detect_bottlenecks():

```python
if stats.get("qwen36_tasks_pending", 0) > 50:
    bottlenecks.append("QWEN36_TASK_BACKLOG")
```

## Status File Enhancement

collab_status.json now includes:
- `qwen36_tasks_pending` field
- `queued_to_tasks` status tracking in searxng_raw

## Bridge Script Integration

Created `scripts/bridge_routed_to_tasks.py` which:
1. Reads items from `searxng_raw WHERE status='routed_to_36'`
2. Creates corresponding `people.tasks[task_type='qwen3.6_task']` entries
3. Marks raw items as `queued_to_tasks` to prevent re-processing

This bridges the old path (searxng_raw triage) to the new daemon infrastructure.