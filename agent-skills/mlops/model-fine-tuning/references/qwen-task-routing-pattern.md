# Qwen Task Routing Pattern

Built 2026-06-22 to route tasks between Qwen 2.5:7b (fast) and Qwen 3.6:27B (powerful) based on priority and task type.

## Rationale
- Qwen 2.5:7b (4.7GB Q6_K) fits 16GB RAM perfectly, ~20 tok/s CPU inference
- Qwen 3.6:27B needs 16GB min, but user prefers 14B+ for agent inference
- Split routing: simple classification/scoring → Qwen 2.5, reasoning/coding → Qwen 3.6

## Priority Levels
1. **HOURLY** (highest) — Time-sensitive enrichment, scoring, filtering
2. **BULK** (routine) — Large-scale scraping, batch processing
3. **REASONING** — Complex analysis, code generation, planning

## Task Type Examples
| Type | Complexity | Route To |
|------|------------|----------|
| data_scoring | Medium | Qwen 2.5 |
| lead_filter | Easy | Qwen 2.5 |
| code_generation | Hard | Qwen 3.6 |
| data_analysis | Hard | Qwen 3.6 |
| db_migration | Hard | Qwen 3.6 |

## Implementation Pattern
```python
def route_task(task_type, priority, complexity):
    if priority == "HOURLY" or complexity == "easy":
        return "qwen2.5:7b"
    return "qwen3.6:27b"  # or fallback to qwen3.5:9b
```

## Status Column Values (from people.tasks)
- priority: HOURLY, BULK
- task_type: unknown, edina_priority, fec_donor_2010, msv_scraper, holehe_no_profiles

## Usage in Skills
- Scraper quality monitor → Qwen 2.5 (classification task)
- Date extraction → Qwen 2.5 (simple parsing)
- Training recommendation → Qwen 3.5/3.6 (reasoning)

See `scripts/qwen_task_router.py` for production implementation.