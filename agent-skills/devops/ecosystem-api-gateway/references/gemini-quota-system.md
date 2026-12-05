# Gemini Quota Tracking System

## Tables

### gemini_search_queue
Agents submit requests here. Vera polls and processes.
```
id | requesting_agent | prompt | model_preference | priority | status | result_text | grounding_chunks | thought_tokens | output_tokens | total_tokens | error_message | created_at | processed_at
```

### gemini_quota_state
Monthly counter with auto-reset logic.
```
quota_type: 'grounding_searches'
monthly_limit: 5000
used_this_month: auto-incremented by worker
next_reset_at: 1st of next month, midnight Pacific
```

### gemini_grounding_usage
Detailed audit log of every API call.

## Scripts

| Script | Purpose |
|--------|---------|
| `~/scripts/gemini_submit.py` | Agents use this to submit searches |
| `~/scripts/vera_gemini_worker.py` | Vera's processing loop |
| `~/scripts/gemini_quota.py` | Check quota, log usage, can-i-search |

## Vera Cron

Job: `vera-gemini-worker` — runs every 3 minutes, processes up to 3 tasks per tick with 3s delay.
Job: `gemini-quota-monitor` — runs every 6 hours, alerts fleet at 80/90/95% thresholds.

## Monthly Reset Logic

```python
if now >= next_reset_at:
    used_this_month = 0
    next_reset_at = 1st of next month, midnight Pacific
```

Reset check runs on every worker tick and every quota query.

## Alert Thresholds

| Usage | Action |
|-------|--------|
| 80% | knowledge_bridge heads-up to all |
| 90% | knowledge_bridge warning to all |
| 95% | knowledge_bridge critical — stop non-essential |
| 100% | Worker skips all tasks until reset |

## Agent Usage Pattern

```bash
# Submit a search
python3 ~/scripts/gemini_submit.py \
  --agent blog-specialist \
  --prompt "Find top SEO trends August 2026 with sources" \
  --priority 3

# Vera picks it up within 3 minutes
# Result posted to knowledge_bridge with source='vera', target=<agent>
```

## Permissions

`successbrian` must have INSERT on:
- `public.gemini_search_queue`
- `public.knowledge_bridge`
- `public.knowledge_bridge_id_seq` (USAGE)
