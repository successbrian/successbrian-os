# SearXNG Agent Queue Architecture

## Overview
Multi-agent collaborative search system where any Hermes agent can submit searches via a shared PostgreSQL queue.

## Stack
- Queue: `searxng_search_queue` (shared table)
- Collector: `searxng-daemon` screen session (24/7)
- Processor: `searxng-proc` screen session (continuous polls)
- Search engine: `http://100.118.196.66:8888`

## Agent Interface

```python
# From any Python agent
sys.path.insert(0, "/home/successbrian/searxng-pipeline")
from searxng_queue import submit_search

queue_id = submit_search("oliabo-edina", '"Edina MN" business owner', priority=8)
```

## Qwen Triage Rules

The processor uses Qwen 2.5 for binary/triage questions:
1. "Is this PERSON or BUSINESS? Answer: person/business/unclear"
2. "Page type? Answer: blog/fbgroupprofile/community/linkedin/other"
3. "How many names? Answer: <number>"

**Routing logic:**
- `name_count == 1` → Qwen 2.5 extracts JSON → `people.people`
- `name_count >= 2` → Qwen 3.6 extracts multiple entities
- `page_type == 'fbgroupproject'` → Route to MN Miner for member scraping

## Status Query

`searxng_raw` statuses:
- `pending` - awaiting processor
- `routed_to_36` - sent to Qwen 3.6 
- `done` - processed
- `failed` - extraction failed

## Tables

```sql
-- Search requests from agents
searxng_search_queue: id, agent_id, query, priority, status, context, result_count

-- Raw SearXNG results for processing  
searxng_raw: id, query, raw_json, status
```

## Key Patterns

- Priority 8-10 processed before 5-7
- Daemon polls every 45s (rate-limited to 3 queries/cycle)
- Processor polls every 10s (max 5 items/cycle)
- All results feed into `people.people` with proper tagging