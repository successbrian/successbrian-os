# SBOS Worker Daemon — Autonomous Task Execution Engine

**Built:** August 10, 2026. Altair session.

## Architecture

```
Agent → INSERT INTO action_items (worker_type='dealsdesk', priority='now')
                          ↓
            sbos_worker.py (polls every 30s)
                          ↓
            classify_task(description)
         ┌────────┬─────────┬──────────┐
         ↓        ↓         ↓          ↓
     llm-code  llm-anal  vera-gemini  llm-general
         ↓        ↓         ↓          ↓
    DeepSeek  DeepSeek  gemini_submit  DeepSeek
    (primary) (primary)   (queue)     (primary)
         ↓
    mark_done() + notify_a2a()
```

## Script: `/home/successbrian/scripts/sbos_worker.py`

- Polls `public.action_items` every 30 seconds
- Classifies tasks into 4 types: llm-code, llm-analysis, vera-gemini, llm-general
- Routes vera-gemini tasks to the search queue (Vera handles them)
- Routes all other tasks to DeepSeek V3 (primary) → Groq 70B (fallback)
- Marks completed tasks with `result_text`, notifies agents via A2A
- Crontab watchdog restarts daemon every minute if dead

## Model Routing

| Model | Priority | Use Case |
|-------|----------|----------|
| DeepSeek V3 (deepseek-chat) | 1 | Primary — all code/analysis/general tasks |
| Groq Llama 3.3 70B | 2 | Fallback when DeepSeek rate-limited/exhausted |

## Database

- Reads: `public.action_items` (columns: id, description, domain, priority, worker_type, status, result_text)
- Writes: status updates, result_text, fleet_knowledge entries
- Permissions needed: SELECT, INSERT, UPDATE on action_items; USAGE on sequence

## Crontab Watchdog

```bash
* * * * * pgrep -f 'sbos_worker.py' > /dev/null || python3 /home/successbrian/scripts/sbos_worker.py >> /home/successbrian/scripts/sbos_worker.log 2>&1 &
```

## Pitfalls

- `result_text` column must exist on action_items (ALTER TABLE ADD COLUMN)
- successbrian needs GRANT INSERT, UPDATE, SELECT on action_items (owned by postgres)
- Status constraint: 'in_progress' must be added to CHECK (default only has pending/done/failed)
- f-string backslash: `f"...{...["key"]}..."` is a syntax error in Python 3.12 — use intermediate variable
